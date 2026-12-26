"""Parse one line of a NUBASE ASCII table into source-neutral records, and render it back."""

import re
from dataclasses import dataclass
from typing import get_args

from nuclear_data_schema import (
    AbundanceRecord,
    DecayRecord,
    HalfLife,
    HalfLifeUnit,
    MassRecord,
    Quantity,
    SpinParityRecord,
    StateRecord,
    StateRef,
    Value,
)
from nuclear_data_schema.elements import ELEMENTS

from .decay import ParsedDecayModes, parse_decay_modes
from .notation import NUMBER, NotationError, absolute_value, ensdf_unc, render_unc_options
from .spin import parse_spin_parity

# Column ranges (1-based, inclusive) from the header of nubase_4.mas20.txt. NUBASE2026
# keeps them but no longer gives a discovery year.
COLUMNS = {
    "mass_number": (1, 3),
    "zzzi": (5, 8),
    "element": (12, 16),
    "label": (17, 17),
    "mass_excess": (19, 31),
    "mass_excess_unc": (32, 42),
    "excitation_energy": (43, 54),
    "excitation_energy_unc": (55, 65),
    "excitation_origin": (66, 67),
    "isomer_uncertain": (68, 68),
    "isomer_inverted": (69, 69),
    "half_life": (70, 78),
    "half_life_unit": (79, 80),
    "half_life_unc": (82, 88),
    "spin_parity": (89, 102),
    "ensdf_year": (103, 104),
    "references": (105, 114),
    "discovery_year": (115, 118),
    "decay_modes": (120, 209),
}

# ZZZi index digit -> state label (NUBASE2020 and NUBASE2026 papers, section 2.2).
LABELS = {"0": "", "1": "m", "2": "n", "3": "p", "4": "q", "5": "r", "6": "x", "8": "i", "9": "j"}
# Following the papers, m…x are the 1st…6th isomers and i, j isobaric analogue states.
KINDS = {"": "ground", **dict.fromkeys("mnpqrx", "isomer"), "i": "ias", "j": "ias"}
EXISTENCE = {"EU": "uncertain", "RN": "disproved"}
NON_EXIST = "non-exist"
_UNITS = "|".join(get_args(HalfLifeUnit))
_LIMIT = re.compile(rf"(?P<rel>[<>~])(?P<value>{NUMBER})(?P<unit>{_UNITS})")


_COLUMN_POSITIONS = {i for a, b in COLUMNS.values() for i in range(a, b + 1)}


def columns(line: str) -> dict[str, str]:
    """The text of each column. Text anywhere else is an error, so nothing is dropped silently."""
    for i, char in enumerate(line, 1):
        if not char.isspace() and i not in _COLUMN_POSITIONS:
            raise NotationError(f"unexpected {char!r} outside the known columns, at position {i}")
    return {k: line[a - 1 : b].strip() for k, (a, b) in COLUMNS.items()}


@dataclass(frozen=True)
class ParsedLine:
    state: StateRecord
    masses: MassRecord
    decay: DecayRecord
    spin_parity: SpinParityRecord | None
    abundance: AbundanceRecord | None
    decay_modes: ParsedDecayModes


def _half_life(c: dict[str, str]) -> tuple[HalfLife | None, str | None]:
    """Returns (half-life, isospin found in the uncertainty column)."""
    t, unit, dt = c["half_life"], c["half_life_unit"], c["half_life_unc"]
    raw = " ".join(x for x in (t, unit, dt) if x)
    isospin = None
    if dt.startswith("T="):  # two IAS records carry their isospin in this column
        isospin, dt = dt.removeprefix("T="), ""
    if not t and not dt:
        if unit:
            raise NotationError(f"half-life unit without value: {raw!r}")
        return None, isospin
    limit = None
    if dt and dt[0] in "<>~":
        m = _LIMIT.fullmatch(dt.replace(" ", ""))
        if not m:
            raise NotationError(f"bad half-life limit {dt!r}")
        limit = Quantity(
            value=Value(value=m["value"], relation=m["rel"], raw=dt), unit=m["unit"]
        )
        dt = ""

    if t in ("stbl", "p-unst"):  # stable nuclides may carry a lower limit, e.g. stbl >9.9Zy
        if unit or dt:
            raise NotationError(f"unexpected half-life detail {raw!r}")
        return HalfLife(kind=t, limit=limit, raw=raw), isospin

    value = None
    if t:
        m = re.fullmatch(rf"(?P<rel>[<>~]?)(?P<value>{NUMBER})(?P<est>#?)", t)
        if not m or not unit:
            raise NotationError(f"bad half-life {raw!r}")
        # `9 s 2#` (81Gem, NUBASE2026) marks only the uncertainty; the paper's comment
        # calls the half-life estimated. The round-trip test still flags it.
        estimate = bool(m["est"]) or dt.endswith("#")
        if dt and not dt.endswith("#") and estimate:
            raise NotationError(f"inconsistent estimate marks in half-life {raw!r}")
        unc = ensdf_unc(m["value"], dt.rstrip("#")) if dt else None
        v = Value(
            value=m["value"],
            unc=unc,
            relation=m["rel"] or "=",
            estimate=estimate,
            raw=" ".join(x for x in (t, c["half_life_unc"] if dt else "") if x),
        )
        value = Quantity(value=v, unit=unit)
    elif unit or dt:
        raise NotationError(f"bad half-life {raw!r}")
    return HalfLife(kind="value", value=value, limit=limit, raw=raw), isospin


def parse_line(line: str, source_id: str) -> ParsedLine:
    c = columns(line)
    a = int(c["mass_number"])
    zzzi = c["zzzi"]
    if not re.fullmatch(r"\d{4}", zzzi):
        raise NotationError(f"bad ZZZi {zzzi!r}")
    z, index = int(zzzi[:3]), zzzi[3]
    label = LABELS.get(index)
    if label is None or label != c["label"]:
        raise NotationError(f"index {index!r} does not match label {c['label']!r}")
    expected = f"{a}{ELEMENTS[z].symbol}"
    if c["element"] != expected:
        raise NotationError(f"element {c['element']!r} does not match Z={z}, A={a}")
    ref = StateRef(z=z, a=a, label=label)

    non_exist = NON_EXIST in line[COLUMNS["mass_excess"][0] - 1 : COLUMNS["excitation_energy_unc"][1]]
    if non_exist:
        mass_excess = excitation = None
        if c["mass_excess"] or c["mass_excess_unc"] or c["excitation_energy"] != NON_EXIST:
            raise NotationError(f"values next to {NON_EXIST!r}")
    else:
        mass_excess = absolute_value(c["mass_excess"], c["mass_excess_unc"])
        excitation = absolute_value(c["excitation_energy"], c["excitation_energy_unc"])

    for key, allowed in (("isomer_uncertain", "*"), ("isomer_inverted", "&")):
        if c[key] not in ("", allowed):
            raise NotationError(f"bad {key} flag {c[key]!r}")
    if c["references"]:
        raise NotationError(f"unexpected references column {c['references']!r}")
    for key in ("ensdf_year", "discovery_year"):
        if c[key] and not c[key].isdigit():
            raise NotationError(f"bad {key} {c[key]!r}")

    half_life, isospin = _half_life(c)
    spin_parity = parse_spin_parity(c["spin_parity"], isospin)
    parsed_modes = parse_decay_modes(c["decay_modes"])
    modes, abundance = parsed_modes.modes, parsed_modes.abundance

    state = StateRecord(
        state=ref,
        kind=KINDS[label],
        existence=EXISTENCE.get(c["excitation_origin"], "established"),
        discovery_year=int(c["discovery_year"]) if c["discovery_year"] else None,
        extra={
            source_id: {
                "zzzi_index": int(index),
                "excitation_origin": c["excitation_origin"] or None,
                "isomer_ordering_uncertain": c["isomer_uncertain"] == "*",
                "isomer_ordering_reversed": c["isomer_inverted"] == "&",
                "values_withheld": non_exist,
                "isospin_in_half_life_column": isospin is not None,
                "ensdf_year": c["ensdf_year"] or None,
            }
        },
    )
    return ParsedLine(
        state=state,
        masses=MassRecord(state=ref, mass_excess_kev=mass_excess, excitation_energy_kev=excitation),
        decay=DecayRecord(state=ref, half_life=half_life, decay_modes=modes),
        spin_parity=SpinParityRecord(state=ref, spin_parity=spin_parity) if spin_parity else None,
        abundance=AbundanceRecord(state=ref, isotopic_abundance=abundance) if abundance else None,
        decay_modes=parsed_modes,
    )


def render_half_life_options(h: HalfLife | None) -> set[tuple[str, str, str]]:
    """Every (T, unit, dT) column triple the source may have written."""
    if h is None:
        return {("", "", "")}
    t = unit = ""
    uncs = {""}
    if h.kind != "value":
        t = h.kind
    elif q := h.value:
        v = q.value
        rel = "" if v.relation == "=" else v.relation
        mark = "#" if v.estimate else ""
        t, unit = f"{rel}{v.value}{mark}", q.unit
        if v.unc is not None:
            uncs = {u + mark for u in render_unc_options(v.value, v.unc)}
    if lim := h.limit:
        uncs = {f"{lim.value.relation}{lim.value.value}{lim.unit}"}
    return {(t, unit, u) for u in uncs}

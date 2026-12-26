"""Round-trip check (ADR 0003): re-render every parsed field and compare it with the source.

Each column is compared exactly after stripping surrounding whitespace. Two
notational choices carry no information and are not compared:

- whitespace that only separates tokens: inside the spin/parity column (`0+  frg T=1`,
  `3/2- frgT=3/2`), around the `;` between decay modes, inside `= ?` and between a
  half-life limit and its unit (`>550 ns`). `p?` for `p ?` does count, because it
  could also be a slip for `p=?`, which means something else;
- whether an uncertainty was written absolutely (`0.30`) or in units of the last
  digit (`30`): the rendering must equal one of the two.

Every other mismatch must be listed in the edition's roundtrip_exceptions.toml with its
rendering and a reason, so an exception can't hide a later change in how it is parsed.
"""

import re
import tomllib
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from nuclear_data_schema import DecayMode
from nuclear_data_schema.elements import ELEMENTS

from .decay import render_abundance_options, render_decay_mode_options
from .notation import render_absolute_value
from .parse import NON_EXIST, columns, parse_line, render_half_life_options
from .spin import render_spin_parity

if TYPE_CHECKING:
    from . import Edition


@dataclass(frozen=True)
class Mismatch:
    state: str  # e.g. "242Amm"
    field: str
    source: str
    rendered: str

    def key(self) -> tuple[str, str, str]:
        return self.state, self.field, self.source


def _join(cols: tuple[str, ...]) -> str:
    return " ".join(x for x in cols if x)


def _mismatches_in_line(line: str, source_id: str) -> Iterator[Mismatch]:
    c = columns(line)
    p = parse_line(line, source_id)
    ref = p.state.state
    extra = p.state.extra[source_id]
    state_id = f"{ref.a}{ELEMENTS[ref.z].symbol}{ref.label}"

    def check(field: str, source: str, options: set[str] | str) -> Iterator[Mismatch]:
        options = {options} if isinstance(options, str) else options
        if source not in options:
            yield Mismatch(state_id, field, source, " | ".join(sorted(options)))

    yield from check("mass_number", c["mass_number"], f"{ref.a:03d}")
    yield from check("zzzi", c["zzzi"], f"{ref.z:03d}{extra['zzzi_index']}")
    yield from check("element", c["element"], f"{ref.a}{ELEMENTS[ref.z].symbol}")
    yield from check("label", c["label"], ref.label)

    if extra["values_withheld"]:
        mass, mass_unc, exc, exc_unc = "", "", NON_EXIST, ""
    else:
        mass, mass_unc = render_absolute_value(p.masses.mass_excess_kev)
        exc, exc_unc = render_absolute_value(p.masses.excitation_energy_kev)
    yield from check("mass_excess", c["mass_excess"], mass)
    yield from check("mass_excess_unc", c["mass_excess_unc"], mass_unc)
    yield from check("excitation_energy", c["excitation_energy"], exc)
    yield from check("excitation_energy_unc", c["excitation_energy_unc"], exc_unc)

    yield from check("excitation_origin", c["excitation_origin"], extra["excitation_origin"] or "")
    yield from check("isomer_uncertain", c["isomer_uncertain"], "*" if extra["isomer_ordering_uncertain"] else "")
    yield from check("isomer_inverted", c["isomer_inverted"], "&" if extra["isomer_ordering_reversed"] else "")
    yield from check("ensdf_year", c["ensdf_year"], extra["ensdf_year"] or "")
    yield from check("discovery_year", c["discovery_year"], str(p.state.discovery_year or ""))

    # Half-life; two IAS records carry their isospin in the uncertainty column instead.
    sp = p.spin_parity.spin_parity if p.spin_parity else None
    half_life_options = render_half_life_options(p.decay.half_life)
    if extra["isospin_in_half_life_column"]:
        assert sp is not None
        half_life_options = {(t, u, f"T={sp.isospin}") for t, u, _ in half_life_options}
        sp = sp.model_copy(update={"isospin": None})
    source_t = (c["half_life"], c["half_life_unit"], c["half_life_unc"])
    if (*source_t[:2], source_t[2].replace(" ", "")) not in half_life_options:
        rendered = " | ".join(_join(o) for o in sorted(half_life_options))
        yield Mismatch(state_id, "half_life", _join(source_t), rendered)

    rendered_sp = render_spin_parity(sp)
    if "".join(c["spin_parity"].split()) != "".join(rendered_sp.split()):
        yield Mismatch(state_id, "spin_parity", c["spin_parity"], rendered_sp)

    parsed = p.decay_modes
    rebuilt = ""
    for i, item in enumerate(parsed.items):
        raw = item.raw if isinstance(item, DecayMode) else "IS" + item.raw
        rebuilt += raw + (parsed.separators[i] if i < len(parsed.separators) else "")
        options = render_decay_mode_options(item) if isinstance(item, DecayMode) else render_abundance_options(item)
        yield from check("decay_modes", re.sub(r"(?<=[=~<>]) (?=\?)", "", raw), options)
    if rebuilt != c["decay_modes"]:
        yield Mismatch(state_id, "decay_modes", c["decay_modes"], rebuilt)
    for sep in parsed.separators:
        yield from check("decay_modes_separator", sep.strip(), ";")


def find_mismatches(edition: "Edition") -> list[Mismatch]:
    return [m for _, line in edition.data_lines() for m in _mismatches_in_line(line, edition.source.id)]


def load_exceptions(path: Path) -> dict[tuple[str, str, str], str]:
    """(state, field, source text) -> expected rendering."""
    data = tomllib.loads(path.read_text())
    result = {}
    for e in data.get("exception", []):
        if not e.get("reason", "").strip():
            raise ValueError(f"exception {e} has no reason")
        result[(e["state"], e["field"], e["source"])] = e["rendered"]
    return result

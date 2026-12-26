"""NUBASE decay-mode column: `B-=97.08 7;EC+B+=2.92 7`, `B-n ?`, `IT=100[gs=0,m=100]`, `IS=99.9855 78`.

`α ?` means the mode is energetically allowed but not observed; `α=?` means it is
observed but its intensity is not known (NUBASE papers, section 2.5).
"""

import re
from dataclasses import dataclass

from nuclear_data_schema import DaughterBranch, DecayMode, Value
from nuclear_data_schema.elements import BY_SYMBOL

from .notation import NUMBER, NotationError, ensdf_unc, render_unc_options

# The closed set of non-cluster mode codes (ADR 0003). Codes documented in the
# Explanation of Table I, plus the multiplicity variants and the few undocumented
# codes the tables actually use (`B` in 126Pdp, `EC+B+` in 204Tl, `B+pA`, `d`).
MODES = {
    "IT", "SF", "A", "p", "2p", "3p", "n", "2n", "3n", "d",
    "EC", "e+", "B+", "B-", "B", "EC+B+", "2B+", "2B-",
    "B-n", "B-2n", "B-3n", "B-4n", "B-p", "B-d", "B-t", "B-A", "B-SF",
    "B+p", "B+2p", "B+3p", "B+A", "B+pA", "B+3Ap", "B+SF", "2G",
}  # fmt: skip
ABUNDANCE = "IS"

# Emission of a nucleus heavier than α: 14C, 24Ne; alternatives joined by '+': 24Ne+26Ne.
_CLUSTER = r"\d+[A-Z][a-z]?(?:\+\d+[A-Z][a-z]?)*"
_MODE = "|".join(re.escape(m) for m in sorted(MODES | {ABUNDANCE}, key=len, reverse=True))
_ITEM = re.compile(
    rf"(?P<mode>{_MODE}|{_CLUSTER})"
    r"(?:(?P<unobserved> ?\?)"
    r"|(?P<rel>[=~<>])(?P<qspace> ?)(?P<unknown>\?)"
    rf"|(?P<rel2>[=~<>])(?P<value>{NUMBER})(?P<est>#)?"
    rf"(?: (?P<unc>{NUMBER})| \+(?P<up>\d+)-(?P<down>\d+))?"
    rf"(?:\[gs=(?P<gs>{NUMBER}),m=(?P<m>{NUMBER})\])?)"
)
_SEPARATOR = re.compile(r"\s*;+\s*")  # the round-trip test flags anything but a single ";"


def _check_cluster(mode: str) -> None:
    if mode in MODES or mode == ABUNDANCE:
        return
    for part in mode.split("+"):
        symbol = re.sub(r"^\d+", "", part)
        if symbol not in BY_SYMBOL:
            raise NotationError(f"unknown decay mode {mode!r}")


def _value(m: re.Match[str], raw: str) -> Value:
    value = m["value"]
    unc = ensdf_unc(value, m["unc"]) if m["unc"] else None
    up = ensdf_unc(value, m["up"]) if m["up"] else None
    down = ensdf_unc(value, m["down"]) if m["down"] else None
    return Value(
        value=value,
        unc=unc,
        unc_plus=up,
        unc_minus=down,
        relation=m["rel2"],
        estimate=bool(m["est"]),
        raw=raw,
    )


@dataclass(frozen=True)
class ParsedDecayModes:
    modes: list[DecayMode]
    abundance: Value | None
    items: list[DecayMode | Value]  # in source order, IS included
    separators: list[str]  # source text between consecutive items


def parse_decay_modes(text: str) -> ParsedDecayModes:
    modes: list[DecayMode] = []
    abundance: Value | None = None
    items: list[DecayMode | Value] = []
    separators: list[str] = []
    pos = 0
    while pos < len(text):
        m = _ITEM.match(text, pos)
        if not m:
            raise NotationError(f"unrecognised decay mode at {text[pos:]!r} in {text!r}")
        raw = m.group(0)
        mode = m["mode"]
        _check_cluster(mode)
        if mode == ABUNDANCE:
            if not m["value"] or abundance is not None:
                raise NotationError(f"bad isotopic abundance in {text!r}")
            abundance = _value(m, raw[len(mode) :])
            items.append(abundance)
        elif m["unobserved"]:
            modes.append(DecayMode(mode=mode, observed=False, raw=raw))
        elif m["unknown"]:
            intensity = Value(relation="?", raw=raw[len(mode) :])
            modes.append(DecayMode(mode=mode, observed=True, intensity=intensity, raw=raw))
        else:
            daughters = []
            if m["gs"] is not None:
                daughters = [
                    DaughterBranch(daughter="gs", intensity=Value(value=m["gs"], raw=f"gs={m['gs']}")),
                    DaughterBranch(daughter="m", intensity=Value(value=m["m"], raw=f"m={m['m']}")),
                ]
            intensity = _value(m, raw[len(mode) :].split("[")[0])
            modes.append(
                DecayMode(mode=mode, observed=True, intensity=intensity, daughters=daughters, raw=raw)
            )
        if mode != ABUNDANCE:
            items.append(modes[-1])
        pos = m.end()
        if pos < len(text):
            sep = _SEPARATOR.match(text, pos) or re.compile(r"\s+").match(text, pos)
            if not sep:
                raise NotationError(f"unrecognised separator at {text[pos:]!r} in {text!r}")
            separators.append(sep.group(0))
            pos = sep.end()
    return ParsedDecayModes(modes, abundance, items, separators)


def _render_intensity_options(v: Value) -> set[str]:
    head = f"{v.relation}{v.value}{'#' if v.estimate else ''}"
    if v.unc is not None:
        return {f"{head} {u}" for u in render_unc_options(v.value, v.unc)}
    if v.unc_plus is not None:
        ups = render_unc_options(v.value, v.unc_plus)
        downs = render_unc_options(v.value, v.unc_minus)
        return {f"{head} +{u}-{d}" for u in ups for d in downs if u.isdigit() and d.isdigit()}
    return {head}


def render_decay_mode_options(d: DecayMode) -> set[str]:
    """Every way the source may have written this decay mode (uncertainty style varies)."""
    if not d.observed:
        return {f"{d.mode} ?"}
    assert d.intensity is not None
    if d.intensity.relation == "?":
        return {f"{d.mode}=?"}
    suffix = ""
    if d.daughters:
        gs, m = d.daughters
        suffix = f"[gs={gs.intensity.value},m={m.intensity.value}]"
    return {f"{d.mode}{i}{suffix}" for i in _render_intensity_options(d.intensity)}


def render_abundance_options(v: Value) -> set[str]:
    return {f"{ABUNDANCE}{i}" for i in _render_intensity_options(v)}

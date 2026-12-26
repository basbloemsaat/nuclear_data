"""Source-neutral output schema shared by all data source packages.

See GLOSSARY.md for the terms used here and docs/adr/0002, 0003 for the design.
Every data source emits one file per quantity family. Each file names its data
source once (provenance at file level), and every record identifies the nuclear
state it belongs to with a `StateRef`.
"""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

# An exact decimal number as a string, e.g. "609.8", "-5951.6", "1.28e-7", "2.5E-8".
DecimalStr = Annotated[str, Field(pattern=r"^-?\d+(\.\d+)?([eE][-+]?\d+)?$")]

Relation = Literal["=", "<", ">", "≤", "≥", "~", "?"]
"""How an evaluated value relates to the true value.

`?` means the quantity exists but no number is known (NUBASE `α=?`: the decay is
observed but its intensity is not known). `value` is then None.
"""


class _Model(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class Value(_Model):
    """An evaluated (or predicted) value in the evaluators' notation (ADR 0003)."""

    value: DecimalStr | None = None
    unc: DecimalStr | None = Field(None, description="Absolute, symmetric uncertainty")
    unc_plus: DecimalStr | None = Field(None, description="Absolute upper uncertainty, if asymmetric")
    unc_minus: DecimalStr | None = Field(None, description="Absolute lower uncertainty, if asymmetric")
    relation: Relation = "="
    estimate: bool = Field(False, description="Systematic estimate (`#` in NUBASE)")
    raw: str = Field(description="The source text this value was parsed from")


# --- Identity -----------------------------------------------------------------

StateKind = Literal["ground", "isomer", "excited_level", "resonance", "ias"]
Existence = Literal["established", "uncertain", "disproved"]


class StateRef(_Model):
    """Identifies a nuclear state across files and sources.

    `label` is "" for the ground state, otherwise the evaluators' label
    (m, n, p, … for isomers; i, j for isobaric analogue states).
    """

    z: int = Field(ge=0, le=200)
    a: int = Field(ge=1, le=400)
    label: str = Field(pattern=r"^[a-z]?$")


class StateRecord(_Model):
    state: StateRef
    kind: StateKind
    existence: Existence = "established"
    discovery_year: int | None = None
    extra: dict[str, dict[str, str | int | bool | None]] = Field(
        default_factory=dict,
        description="Source-specific columns, namespaced by data source id",
    )


# --- Quantity families ----------------------------------------------------------


class MassRecord(_Model):
    state: StateRef
    mass_excess_kev: Value | None = None
    excitation_energy_kev: Value | None = None


HalfLifeUnit = Literal[
    "ys", "zs", "as", "fs", "ps", "ns", "us", "ms", "s", "m", "h", "d",
    "y", "ky", "My", "Gy", "Ty", "Py", "Ey", "Zy", "Yy",
]  # fmt: skip


class Quantity(_Model):
    """A value with the unit it was given in."""

    value: Value
    unit: HalfLifeUnit


class HalfLife(_Model):
    kind: Literal["value", "stbl", "p-unst"]
    value: Quantity | None = Field(None, description="Set when kind is 'value'")
    limit: Quantity | None = Field(
        None,
        description="Experimental limit given next to an estimate, e.g. 10# ms with >400 ns",
    )
    raw: str


class DaughterBranch(_Model):
    """Share of a decay feeding a specific daughter state, e.g. [gs=12,m=88]."""

    daughter: Literal["gs", "m"]
    intensity: Value


class DecayMode(_Model):
    mode: str = Field(description="Decay mode code as the source writes it, e.g. B-, B-2n, IT, 14C")
    observed: bool = Field(
        description="False when energetically allowed but not observed (NUBASE `α ?`)"
    )
    intensity: Value | None = Field(None, description="Branching ratio in %; None when not observed")
    daughters: list[DaughterBranch] = Field(default_factory=list)
    raw: str


class DecayRecord(_Model):
    state: StateRef
    half_life: HalfLife | None = None
    decay_modes: list[DecayMode] = Field(default_factory=list)


class JPi(_Model):
    """One candidate spin/parity assignment."""

    spin: str | None = Field(None, pattern=r"^\d+(/2)?$")
    spin_bound: Literal[">"] | None = None
    spin_tentative: bool = False
    parity: Literal["+", "-"] | None = None
    parity_tentative: bool = False
    parity_estimate: bool = False
    estimate: bool = Field(
        False, description="Marked `#` on its own, as in `1-#,2-#`; the whole assignment is then an estimate"
    )


class SpinParity(_Model):
    options: list[JPi] = Field(default_factory=list)
    range: bool = Field(False, description="options are the two ends of a range, e.g. (1/2:9/2)+")
    measured: bool = Field(False, description="Spin directly measured (`*`)")
    estimate: bool = Field(False, description="Systematic estimate (`#`)")
    same_as_alpha_parent: bool = Field(False, description="NUBASE `am`")
    fragmented: bool = Field(False, description="NUBASE `frg`: fragmented state")
    isospin: str | None = Field(None, pattern=r"^\d+(/2)?$")
    raw: str


class SpinParityRecord(_Model):
    state: StateRef
    spin_parity: SpinParity


class AbundanceRecord(_Model):
    state: StateRef
    isotopic_abundance: Value


# --- Files ----------------------------------------------------------------------

SourceKind = Literal["evaluation", "model", "compilation"]
Family = Literal["states", "masses", "decay", "spin_parity", "abundances", "levels"]


class SourceMeta(_Model):
    id: str = Field(pattern=r"^[a-z0-9-]+$", description="Fixed, versioned slug (ADR 0006)")
    kind: SourceKind
    title: str
    citation: str
    license: str
    license_url: str
    upstream_url: str
    input_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")


class _File(_Model):
    source: SourceMeta


class StatesFile(_File):
    family: Literal["states"] = "states"
    records: list[StateRecord]


class MassesFile(_File):
    family: Literal["masses"] = "masses"
    records: list[MassRecord]


class DecayFile(_File):
    family: Literal["decay"] = "decay"
    records: list[DecayRecord]


class SpinParityFile(_File):
    family: Literal["spin_parity"] = "spin_parity"
    records: list[SpinParityRecord]


class AbundancesFile(_File):
    family: Literal["abundances"] = "abundances"
    records: list[AbundanceRecord]


FILE_MODELS: dict[str, type[_File]] = {
    "states": StatesFile,
    "masses": MassesFile,
    "decay": DecayFile,
    "spin_parity": SpinParityFile,
    "abundances": AbundancesFile,
}

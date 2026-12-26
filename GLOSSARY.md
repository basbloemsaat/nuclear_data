# Nuclear Data Visualization

Interactive, source-faithful visualizations of evaluated nuclear data, aimed at the curious student but able to drill down to full evaluator detail.

## Language

### Nuclei

**Nuclide**:
A nuclear species identified by its proton number Z and neutron number N. Shown as one square on the **Segrè chart**.
_Avoid_: Isotope (as a noun for a single species), nucleus

**Nuclear state**:
Any state of a **nuclide** that an **evaluation** lists. Each has a **state kind**. Every **nuclide** has at least a ground state. The **Segrè chart** and **decay chains** use only ground states and **isomers**. The other kinds are kept for lookups and later views.
_Avoid_: Level (alone; reserved for **level schemes**), entry, record

**State kind**:
One of ground state, **isomer**, **excited level**, resonance or isobaric analogue state (IAS). The parser derives it from the source's notation. In NUBASE2020 and NUBASE2026, following the papers, `m` to `x` are the 1st to 6th isomers and `i`, `j` are IAS, so NUBASE produces no excited levels or resonances (its ASCII header suggests `p`, `q`, `r` may be levels, but the data can't tell them apart).

**Excited level**:
A **nuclear state** that an **evaluation** lists as an excited level but not as an **isomer** (e.g. from ENSDF).
_Avoid_: Level (alone; reserved for **level schemes**)

**Isomer**:
A long-lived excited **nuclear state**, marked m, n, … after the mass number (e.g. ²⁴²ᵐAm).
_Avoid_: Metastable state

**Isotopes / isotones / isobars**:
Relations between **nuclides** that share Z, N or A respectively. Used only to describe a relation, never as the name of a single thing.

### Views

**Segrè chart**:
The two-dimensional map of all **nuclides**, with N on the horizontal axis and Z on the vertical axis.
_Avoid_: Table of nuclides, chart of nuclides, isotope table

**Decay chain**:
The graph of **nuclear states** reached from a starting state by following **decay modes** and their branching ratios until stable **nuclides** are reached.
_Avoid_: Decay series (except for the four classical natural series)

**Level scheme**:
The excited levels of a nucleus and the γ transitions between them, as reached during a **decay chain**.

**Cell colouring**:
The property of a **nuclide** that determines the colour of its square on the **Segrè chart** (e.g. primary **decay mode**, half-life, discovery year). Exactly one is active at a time.
_Avoid_: Colour scheme, colour (alone; reserved for **colour charge**)

**Detail level**:
One of the fixed amounts of information the **Segrè chart** shows in each cell, chosen by zoom: Overview (colour only), Symbol (adds element symbol and A), Summary (adds half-life or stable/abundance, and **primary decay mode**), Full (adds mass excess, spin and parity, and the isomer list). A value that doesn't fit falls back to a lower detail level and is never rounded.
_Avoid_: Zoom level (that's the viewport scale, not what is shown)

**Overlay**:
A reference drawn over the **Segrè chart** that is not a property of a single **nuclide**: magic numbers, the line of stability, drip lines.

**Feynman explorer**:
The general-purpose tool for Standard Model **processes** at tree level, separate from the nuclide data. It has a curated catalogue and, later, a free-form editor.

### Data and correctness

**Data source**:
A versioned, citable body of data that supplies values to the app. It has one of three kinds: **evaluation**, **model** or **compilation**. NUBASE2020 and NUBASE2026 are separate data sources.
_Avoid_: Database, dataset, source (alone)

**Evaluation**:
A **data source** that is a published, peer-reviewed assessment of measured data (e.g. NUBASE2020, NUBASE2026, AME2020, ENSDF, PDG).

**Model**:
A **data source** whose values come from a theoretical calculation (e.g. FRDM, HFB mass tables).

**Compilation**:
A **data source** that collects measurements without evaluating them (e.g. EXFOR).

**Evaluated value**:
A value taken directly from an **evaluation**, together with its uncertainty, in the evaluators' notation.

**Relation**:
How an **evaluated value** relates to the true value: `=`, `<`, `>`, `≤`, `≥`, `~` (approximately) or `?` (the quantity exists but no number is known, e.g. NUBASE `B-=?`: the decay is observed but its intensity is unknown). Not the same as a **decay mode** that is energetically allowed but not observed (NUBASE `B- ?`), which has no intensity at all.

**Predicted value**:
A value taken from a **model**. Always labelled as a model prediction.

**Quantity family**:
A group of related quantities that always come from the same **data source**: nuclear states (which states exist, their **state kind**, existence and discovery year); masses (including excitation energies); half-lives and **decay modes**; spin and parity; **isotopic abundances**; levels.

**Active source**:
The **data source** currently selected for one **quantity family**. A missing value in the active source is shown as missing, never filled in from another **data source**.

**Preset**:
A named choice of **active source** for every **quantity family** at once (e.g. "NUBASE2020 only").

**Systematic estimate**:
An **evaluated value** that the evaluators estimated from trends rather than measured (marked `#` in NUBASE). Always visibly marked as an estimate.
_Avoid_: Extrapolation, guess

**Reference data**:
Fixed facts that aren't evaluated quantities and can't be switched, such as element symbols and element names (by language). It lives in the schema package, is cited, and is not a **data source**.

**Derived value**:
A value computed reproducibly from values of the **active sources** (e.g. N = A − Z, a Q-value, binding energy per nucleon) and labelled as derived wherever it is shown.

**Decay mode**:
One way a **nuclear state** decays (β⁻, β⁺, EC, α, IT, SF, …), with its branching ratio.

**Primary decay mode**:
The **decay mode** with the largest branching ratio. If ratios are missing, it is the first mode the **evaluation** lists. It is a **derived value**.

**Stable**:
A **nuclear state** that the **evaluation** marks as stable (`stbl`). A primordial radioactive **nuclide** such as ²⁰⁹Bi has an **isotopic abundance** but is not stable.
_Avoid_: Quasi-stable, effectively stable

**Isotopic abundance**:
The natural fraction of a **nuclide** among the **isotopes** of its element (`IS=` in NUBASE). An **evaluated value**, but not a **decay mode**.

### Particle physics

**Process**:
A particle interaction with defined initial and final particles (e.g. e⁺e⁻ → μ⁺μ⁻, n → p e⁻ ν̄ₑ), drawn as one or more **Feynman diagrams**.
_Avoid_: Reaction (reserved for nuclear reactions), decay (when meaning the particle-level process)

**Feynman diagram**:
A tree-level graph of **vertices** and propagators that represents one contribution to a **process**.

**Vertex**:
A point in a **Feynman diagram** where particles meet. Valid only if it is an allowed Standard Model coupling and satisfies every **conservation rule**.

**Conservation rule**:
A quantity that must balance at every **vertex**: electric charge, lepton number per flavour, baryon number and **colour charge**.

**Colour charge**:
The QCD charge carried by quarks and gluons.
_Avoid_: Colour (alone)

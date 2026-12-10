import json
from pathlib import Path

# Column ranges (1-based, inclusive) as documented in the header of nubase_4.mas20.txt.
_COLUMNS = {
    "mass_number": (1, 3),
    "zzzi": (5, 8),
    "element": (12, 16),
    "state": (17, 17),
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
    "discovery_year": (115, 118),
    "decay_modes": (120, 209),
}


def _slice(line: str, key: str) -> str:
    start, end = _COLUMNS[key]
    return line[start - 1 : end].strip()


def _parse_float(raw: str) -> tuple[float | None, bool]:
    """Parse a numeric field, returning (value, from_systematics)."""
    if not raw:
        return None, False
    from_systematics = "#" in raw
    cleaned = raw.replace("#", "").strip()
    if not cleaned:
        return None, from_systematics
    try:
        return float(cleaned), from_systematics
    except ValueError:
        return None, from_systematics


def _parse_line(line: str) -> dict[str, object]:
    zzzi = _slice(line, "zzzi")
    z = int(zzzi[:3])
    isomer_index = int(zzzi[3]) if len(zzzi) > 3 and zzzi[3].isdigit() else 0

    mass_excess, mass_excess_systematic = _parse_float(_slice(line, "mass_excess"))
    mass_excess_unc, _ = _parse_float(_slice(line, "mass_excess_unc"))
    excitation_energy, excitation_systematic = _parse_float(
        _slice(line, "excitation_energy")
    )
    excitation_energy_unc, _ = _parse_float(_slice(line, "excitation_energy_unc"))
    discovery_year_raw = _slice(line, "discovery_year")

    return {
        "mass_number": int(_slice(line, "mass_number")),
        "atomic_number": z,
        "isomer_index": isomer_index,
        "element": _slice(line, "element"),
        "state": _slice(line, "state") or None,
        "mass_excess_kev": mass_excess,
        "mass_excess_from_systematics": mass_excess_systematic,
        "mass_excess_unc_kev": mass_excess_unc,
        "excitation_energy_kev": excitation_energy,
        "excitation_energy_from_systematics": excitation_systematic,
        "excitation_energy_unc_kev": excitation_energy_unc,
        "half_life": _slice(line, "half_life") or None,
        "half_life_unit": _slice(line, "half_life_unit") or None,
        "half_life_unc": _slice(line, "half_life_unc") or None,
        "spin_parity": _slice(line, "spin_parity") or None,
        "discovery_year": int(discovery_year_raw) if discovery_year_raw.isdigit() else None,
        "decay_modes": _slice(line, "decay_modes") or None,
    }


def create_data_source() -> Path:
    # reads the nubase_4.mas20.txt file from src and create a json file in dist
    src_dir = Path(__file__).resolve().parent.parent
    src_path = src_dir / "nubase_4.mas20.txt"
    dist_dir = src_dir.parent / "dist"
    dist_dir.mkdir(parents=True, exist_ok=True)
    output_path = dist_dir / "nubase_2020.json"

    nuclides: list[dict[str, object]] = []
    with open(src_path, encoding="utf-8") as f:
        for line in f:
            if not line.strip() or line.startswith("#"):
                continue
            nuclides.append(_parse_line(line))

    output_path.write_text(json.dumps(nuclides, indent=2))
    return output_path


def main() -> None:
    output_path = create_data_source()
    print(f"Wrote {output_path}")

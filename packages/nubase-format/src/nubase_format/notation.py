"""NUBASE number notation: values, ENSDF-style uncertainties and their rendering.

Uncertainties follow ENSDF style (NUBASE papers, Explanation of Table I):
an uncertainty written without a decimal point is in units of the last digit
of the value (`25.9 23` is 25.9 ± 2.3, `1.28e-7 25` is (1.28 ± 0.25)e-7).
An uncertainty written with a decimal point is absolute (`83.4 13.2`).
Mass and excitation-energy columns always hold absolute uncertainties.
"""

import re
from decimal import Decimal

from nuclear_data_schema import Value

NUMBER = r"\d+(?:\.\d+)?(?:[eE]-?\d+)?"


class NotationError(ValueError):
    """Source text that the parser does not recognise. Fails the build (ADR 0003)."""


def _ulp(value: str) -> Decimal:
    """One unit in the last written digit of `value`, e.g. "1.28e-7" -> 1E-9."""
    return Decimal((0, (1,), Decimal(value).as_tuple().exponent))


def ensdf_unc(value: str, unc: str) -> str:
    """Absolute uncertainty as a decimal string."""
    if "." in unc or "e" in unc.lower():
        return unc
    if not unc.isdigit():
        raise NotationError(f"bad uncertainty {unc!r}")
    return str(Decimal(int(unc)).scaleb(_ulp(value).as_tuple().exponent))


def render_unc_options(value: str, unc: str) -> set[str]:
    """Every way the source may have written `unc`: absolute, or in last-digit units."""
    options = {unc}
    steps = Decimal(unc) / _ulp(value)
    if steps == steps.to_integral_value():
        options.add(str(int(steps)))
    return options


def absolute_value(text: str, unc_text: str) -> Value | None:
    """A mass-style column pair: value and absolute uncertainty, `#` marking estimates."""
    raw = f"{text} {unc_text}".strip()
    if not text and not unc_text:
        return None
    estimate = text.endswith("#")
    if estimate != unc_text.endswith("#"):
        raise NotationError(f"inconsistent estimate marks in {raw!r}")
    value, unc = text.rstrip("#"), unc_text.rstrip("#")
    if not re.fullmatch(r"-?" + NUMBER, value) or not re.fullmatch(NUMBER, unc):
        raise NotationError(f"bad value {raw!r}")
    return Value(value=value, unc=unc, estimate=estimate, raw=raw)


def render_absolute_value(v: Value | None) -> tuple[str, str]:
    if v is None:
        return "", ""
    mark = "#" if v.estimate else ""
    return f"{v.value}{mark}", f"{v.unc}{mark}"

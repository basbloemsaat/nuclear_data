"""NUBASE spin-and-parity column: `3/2-*`, `(1,2)+`, `(3-,4-)#`, `(1/2:9/2)+`, `0+  frg T=1`, `am`.

Parentheses mark tentative spin and/or parity; `*` directly measured; `#`
systematic estimate; `am` same Jπ as the α-decay parent; `frg` fragmented state;
`1-#,2-#` marks each candidate separately; `T=` isospin of an isobaric analogue state (NUBASE papers, Explanation of Table I).
"""

import re

from nuclear_data_schema import JPi, SpinParity

from .notation import NotationError

_SPIN = r"\d+(?:/2)?"
_TOKEN = re.compile(rf">|{_SPIN}|\(\+#\)|\(-#\)|\(\+\)|\(-\)|[+\-(),:]")


class _Parser:
    def __init__(self, text: str):
        self.text = text
        self.tokens = _TOKEN.findall(text)
        if "".join(self.tokens) != text:
            raise NotationError(f"unrecognised spin/parity {text!r}")
        self.pos = 0
        self.range = False

    def peek(self) -> str | None:
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def take(self, *expected: str) -> str:
        tok = self.peek()
        if tok is None or (expected and tok not in expected):
            raise NotationError(f"unexpected {tok!r} in spin/parity {self.text!r}")
        self.pos += 1
        return tok

    @staticmethod
    def _parity(tok: str | None) -> tuple[str | None, bool, bool] | None:
        """(parity, tentative, estimate) for a parity token, else None."""
        return {
            "+": ("+", False, False),
            "-": ("-", False, False),
            "(+)": ("+", True, False),
            "(-)": ("-", True, False),
            "(+#)": ("+", True, True),
            "(-#)": ("-", True, True),
        }.get(tok or "")

    def j(self, tentative: bool) -> JPi:
        bound = self.take() if self.peek() == ">" else None
        spin = self.take() if self.peek() and re.fullmatch(_SPIN, self.peek()) else None
        parity, ptent, pest = None, False, False
        if p := self._parity(self.peek()):
            self.take()
            parity, ptent, pest = p
            if tentative:
                if ptent:
                    raise NotationError(f"nested parentheses in spin/parity {self.text!r}")
                ptent = True
        if spin is None and parity is None:
            raise NotationError(f"empty spin/parity term in {self.text!r}")
        return JPi(
            spin=spin,
            spin_bound=bound,
            spin_tentative=tentative and spin is not None,
            parity=parity,
            parity_tentative=ptent,
            parity_estimate=pest,
        )

    def item(self) -> list[JPi]:
        if self.peek() != "(":
            return [self.j(tentative=False)]
        self.take("(")
        inner = [self.j(tentative=True)]
        while self.peek() in (",", ":"):
            if self.take() == ":":
                self.range = True
            inner.append(self.j(tentative=True))
        self.take(")")
        if outer := self._parity(self.peek()):
            self.take()
            parity, ptent, pest = outer
            inner = [
                o if o.parity else o.model_copy(
                    update={"parity": parity, "parity_tentative": ptent, "parity_estimate": pest}
                )
                for o in inner
            ]
        return inner

    def parse(self) -> tuple[list[JPi], bool]:
        options = self.item()
        while self.peek() == ",":
            self.take()
            options += self.item()
        if self.peek() is not None:
            raise NotationError(f"trailing {self.peek()!r} in spin/parity {self.text!r}")
        if self.range and len(options) != 2:
            raise NotationError(f"bad spin range {self.text!r}")
        return options, self.range


def parse_spin_parity(text: str, isospin_elsewhere: str | None = None) -> SpinParity | None:
    raw = text
    if not text and not isospin_elsewhere:
        return None
    isospin = isospin_elsewhere
    if "T=" in text:
        text, isospin = text.split("T=")
        text = text.rstrip()
        if not re.fullmatch(_SPIN, isospin):
            raise NotationError(f"bad isospin in {raw!r}")
    fragmented = text.endswith("frg")
    if fragmented:
        text = text.removesuffix("frg").rstrip()
    if text == "am":
        return SpinParity(same_as_alpha_parent=True, fragmented=fragmented, isospin=isospin, raw=raw)
    measured = text.endswith("*")
    estimate = text.endswith("#")
    if measured or estimate:
        text = text[:-1]
    if estimate and "#" in text and "(" not in text:  # each candidate has its own mark: 1-#,2-#
        parts = text.split(",")
        if not all(p.endswith("#") for p in parts[:-1]):
            raise NotationError(f"inconsistent estimate marks in spin/parity {raw!r}")
        options, is_range = _Parser(",".join(p.removesuffix("#") for p in parts)).parse()
        options = [o.model_copy(update={"estimate": True}) for o in options]
    else:
        options, is_range = _Parser(text).parse() if text else ([], False)
    return SpinParity(
        options=options,
        range=is_range,
        measured=measured,
        estimate=estimate,
        fragmented=fragmented,
        isospin=isospin,
        raw=raw,
    )


def _parity_suffix(o: JPi) -> str:
    if o.parity is None:
        return ""
    if o.parity_estimate:
        return f"({o.parity}#)"
    if o.parity_tentative:
        return f"({o.parity})"
    return o.parity


def _spin(o: JPi) -> str:
    return f"{o.spin_bound or ''}{o.spin or ''}"


def _outer(o: JPi) -> str | None:
    """Parity written outside the parentheses of a tentative-spin group."""
    if o.parity is None or (o.parity_tentative and not o.parity_estimate):
        return None
    return _parity_suffix(o)


def _render_core(sp: SpinParity) -> str:
    groups: list[str] = []
    i = 0
    opts = sp.options
    while i < len(opts):
        o = opts[i]
        if not o.spin_tentative:
            groups.append(_spin(o) + _parity_suffix(o) + ("#" if o.estimate else ""))
            i += 1
            continue
        outer = _outer(o)
        run = [o]
        i += 1
        while i < len(opts) and opts[i].spin_tentative and _outer(opts[i]) == outer:
            run.append(opts[i])
            i += 1
        inner = [_spin(r) + ("" if outer is not None else (r.parity or "")) for r in run]
        groups.append("(" + (":" if sp.range else ",").join(inner) + ")" + (outer or ""))
    return ",".join(groups)


def render_spin_parity(sp: SpinParity | None) -> str:
    if sp is None:
        return ""
    core = "am" if sp.same_as_alpha_parent else _render_core(sp)
    marked = any(o.estimate for o in sp.options)
    core += "*" if sp.measured else "#" if sp.estimate and not marked else ""
    parts = [core] if core else []
    if sp.fragmented:
        parts.append("frg")
    if sp.isospin:
        parts.append(f"T={sp.isospin}")
    return " ".join(parts)

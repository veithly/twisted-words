"""Canonical words in finite cyclic amalgams sharing one central generator.

A group is specified by a central generator z of order k and generators
g_i with g_i ** m_i = z ** t_i.  There are no other relations apart
from centrality. Normal forms use each generator's least nonnegative power.
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import chain
from typing import Iterable, NamedTuple


class Form(NamedTuple):
    center: int
    syllables: tuple[tuple[int, int], ...]


def _integer(value: int, name: str) -> int:
    if type(value) is not int:
        raise TypeError(f"{name} must be an int, not {type(value).__name__}")
    return value


@dataclass(frozen=True, init=False)
class Group:
    k: int
    factors: tuple[tuple[int, int], ...]

    def __init__(self, k: int, factors: Iterable[tuple[int, int]]) -> None:
        if _integer(k, "central order") < 1:
            raise ValueError("central order must be positive")
        pairs = []
        for order, twist in factors:
            if _integer(order, "factor order") < 2:
                raise ValueError("factor order must be at least two")
            pairs.append((order, _integer(twist, "twist") % k))
        object.__setattr__(self, "k", k)
        object.__setattr__(self, "factors", tuple(pairs))

    def reduce(self, powers: Iterable[tuple[int, int]], center: int = 0) -> Form:
        """Consume (zero-based generator, signed exponent) pairs exactly once."""
        phase = _integer(center, "central power") % self.k
        stack: list[tuple[int, int]] = []
        for i, exponent in powers:
            if not 0 <= _integer(i, "factor index") < len(self.factors):
                raise IndexError("factor index out of range")
            e = _integer(exponent, "exponent")
            order, twist = self.factors[i]
            if stack and stack[-1][0] == i:
                e += stack.pop()[1]
            carry, rest = divmod(e, order)
            phase = (phase + carry * twist) % self.k
            if rest:
                stack.append((i, rest))
        return Form(phase, tuple(stack))

    def multiply(self, *words: Form) -> Form:
        """Concatenate forms interpreted in this group, then normalize."""
        return self.reduce(chain.from_iterable(w.syllables for w in words),
                           sum(w.center for w in words))

    def inverse(self, word: Form) -> Form:
        """Compute a two-sided inverse without expanding any exponent."""
        return self.reduce(((i, -e) for i, e in reversed(word.syllables)),
                           -word.center)

    def conjugate(self, word: Form, by: Form) -> Form:
        """Return by * word * by^-1."""
        return self.multiply(by, word, self.inverse(by))

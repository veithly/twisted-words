import itertools
import random
import unittest

from twisted_words import Group, Form


def slow(group, powers, center=0):
    """Expand small inputs, replace inverses, remove rightmost full runs."""
    expanded = []
    for i, e in powers:
        m, t = group.factors[i]
        if e < 0:
            center += e * t
            e = -e * (m - 1)
        expanded.extend([i] * e)
    while True:
        for end in range(len(expanded), 0, -1):
            i = expanded[end - 1]
            m, t = group.factors[i]
            if end >= m and expanded[end - m:end] == [i] * m:
                del expanded[end - m:end]
                center += t
                break
        else:
            break
    return Form(center % group.k, tuple(
        (i, len(list(run))) for i, run in itertools.groupby(expanded)))


class TestTwists(unittest.TestCase):
    def setUp(self):
        self.group = Group(13, [(4, -3), (5, 7), (6, 0)])

    def test_complete_small_words(self):
        alphabet = list(itertools.product(range(3), [-1, 1]))
        for length in range(6):
            for w in itertools.product(alphabet, repeat=length):
                self.assertEqual(self.group.reduce(iter(w), -2),
                                 slow(self.group, w, -2))

    def test_group_laws(self):
        rng = random.Random(771)
        g = self.group
        for _ in range(500):
            a, b, c = [
                g.reduce(((rng.randrange(3), rng.randrange(-100, 101))
                          for _ in range(20)), rng.randrange(-100, 101))
                for _ in range(3)]
            self.assertEqual(g.multiply(g.multiply(a, b), c),
                             g.multiply(a, g.multiply(b, c)))
            self.assertEqual(g.multiply(a, g.inverse(a)), g.multiply())
            self.assertEqual(g.multiply(g.inverse(a), a), g.multiply())
            self.assertEqual(g.inverse(g.multiply(a, b)),
                             g.multiply(g.inverse(b), g.inverse(a)))
            self.assertEqual(g.conjugate(g.conjugate(a, b), g.inverse(b)), a)

    def test_nested_cancellations(self):
        g = self.group
        word = [(0, 1), (1, 2), (2, 6), (1, 3), (0, 3)]
        self.assertEqual(g.reduce(word), Form(4, ()))
        self.assertEqual(g.reduce([]), Form(0, ()))

    def test_unbounded_exponents(self):
        e = 1 << 50000
        form = self.group.reduce([(1, -5 * e - 1)])
        self.assertEqual(form, Form(((-e - 1) * 7) % 13, ((1, 4),)))

    def test_no_center_or_factors(self):
        self.assertEqual(Group(1, [(11, 10)]).reduce([(0, 22)], -71), Form(0, ()))
        self.assertEqual(Group(7, []).reduce([], -11), Form(3, ()))
        self.assertEqual(Group(12, [(9, 6)]).reduce([(0, 18)]), Form(0, ()))

    def test_bad_input(self):
        for args in [(0, []), (-4, []), (1, [(1, 0)])]:
            with self.assertRaises(ValueError):
                Group(*args)
        with self.assertRaises(TypeError):
            Group(True, [])
        for i in [-1, 3]:
            with self.assertRaises(IndexError):
                self.group.reduce([(i, 0)])
        for w in [[(True, 2)], [(0, 1.5)]]:
            with self.assertRaises(TypeError):
                self.group.reduce(w)


if __name__ == "__main__":
    unittest.main()

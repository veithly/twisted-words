# Twisted words

A dependency-free Python normalizer for free products with a shared cyclic
center. Use it to compare words, multiply them, or take inverses without
expanding powers or losing central factors.

Suppose a presentation has one central generator `z` with `z^k = 1`, and
generators `g_i` subject only to `g_i^m_i = z^t_i`. The input pairs to
`Group` are `(m_i, t_i)`; generator indices are zero-based. Setting
`k = 1` recovers ordinary free products of finite cyclic groups.

```python
>>> from twisted_words import Group
>>> g = Group(13, [(4, -3), (5, 7), (6, 0)])
>>> w = g.reduce([(0, 1), (1, 2), (2, 6), (1, 3), (0, 3)])
>>> w
Form(center=4, syllables=())
>>> g.multiply(w, g.inverse(w))
Form(center=0, syllables=())
>>> g.reduce([(0, -1)])
Form(center=3, syllables=((0, 3),))

```

The first example has no surviving syllables yet is **not** the identity.
Powers may be arbitrary signed Python integers. Group orders and twists must
be integers, with `k >= 1` and each `m_i >= 2`. A `Form` does not store its
group: compare it only with forms for the same presentation.

## Why this is canonical

Keep a central residue and a stack of nonzero residues. When the next power
shares a generator with the top, merge them. Divide the total power by its
factor order using Euclidean division; move the quotient times the twist
into the center and keep only the nonzero remainder. This preserves the
represented group element.

For uniqueness, consider appending a generator power to the set of all
normal forms. Appending two powers of the same generator acts like appending
their sum, by Euclidean division, including when a zero remainder pops the
top. These actions are invertible; a full factor order acts exactly by the
claimed central shift, and central shifts commute with every append. Thus
equivalent input words induce the same action, hence agree on the empty
form. Conversely, reading a normal form from the empty form returns itself.

The algorithm uses one pass and at most one push and one pop per input
syllable. Memory is proportional to peak stack depth. For unbounded powers,
integer operations additionally depend on the operand bit lengths.

## Verify

Python 3.10+; no installation required. From this directory:

```sh
python3 -B -m unittest -v
python3 -B -m doctest README.md
```

Tests include an independent rightmost-run expansion oracle for all 9,331
words of length at most five over three generators and their inverses,
500 seeded group-law trials, negative twists, and a 50,001-bit exponent.

MIT licensed. See LICENSE.

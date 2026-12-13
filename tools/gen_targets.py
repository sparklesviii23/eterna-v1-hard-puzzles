"""Engineered target families for the five hardness categories.

Every generator returns (category, family, dot-bracket). Targets are checked for balance, hairpin >= 3,
length 30..180.
"""
import random
from v1lib import valid_target


def helix(n, inner):
    return '(' * n + inner + ')' * n


def hp(stem, loop):
    return helix(stem, '.' * loop)


def ml(branches, linkers):
    """multiloop interior: linkers[0] b0 linkers[1] b1 ... linkers[k]"""
    s = '.' * linkers[0]
    for b, l in zip(branches, linkers[1:]):
        s += b + '.' * l
    return s


# ---------- (a) razor's edge: tight bulges, 2-3 bp stems, asymmetric loops, lone pairs in loops ----------
def gen_razor(rng):
    def module():
        k = rng.random()
        if k < 0.25:  # 2-bp stem triloop hairpin behind a 1-nt bulge
            return helix(rng.choice([2, 3]), '.' + hp(2, 3)) if rng.random() < .5 else helix(rng.choice([2, 3]), hp(2, rng.choice([3, 4])) + '.')
        if k < 0.5:  # lone pair inside asymmetric internal loop
            a, b = rng.choice([(1, 4), (2, 5), (0, 3), (1, 6), (3, 1)])
            return helix(rng.choice([2, 3]), '.' * a + '(' + '.' * rng.choice([1, 2]) + hp(rng.choice([2, 3]), rng.choice([3, 4])) + '.' * rng.choice([1, 3]) + ')' + '.' * b)
        if k < 0.75:  # zigzag of 1-nt bulges with 1-2 bp steps
            inner = hp(rng.choice([2, 3]), rng.choice([3, 4]))
            for _ in range(rng.choice([2, 3, 4])):
                st = rng.choice([1, 2])
                inner = helix(st, inner + '.') if rng.random() < .5 else helix(st, '.' + inner)
            return helix(2, inner)
        a, b = rng.choice([(0, 5), (1, 7), (5, 1), (2, 8), (6, 0)])  # big asymmetric loop, short stems
        return helix(rng.choice([2, 3]), '.' * a + hp(rng.choice([2, 3]), rng.choice([3, 4, 5])) + '.' * b)
    mods = [module() for _ in range(rng.choice([1, 2, 2, 3]))]
    if len(mods) == 1:
        t = '..' + mods[0] + '..'
    else:
        t = '.' + helix(rng.choice([2, 3, 4]), ml(mods, [rng.choice([0, 1, 2]) for _ in range(len(mods) + 1)])) + '.'
    return 'a', 'razor', t


# ---------- (b) Vienna-2-refuted motifs (eterna-open certificates) embedded in fresh contexts ----------
V2_MOTIFS = {
    # name: function building a concrete substructure realising the refuted motif
    'chicken_feet': lambda r: '(' + '.' + hp(2, 3) + '.' + hp(2, 3) + '...' + ')',            # motif 36540 (.((...)).((...))...)
    'zigzag': lambda r: '(((' + '.' + hp(r.choice([2, 3]), r.choice([3, 4])) + ').).)',      # motif 2655 (((.[]).).)
    'bulge_lone': lambda r: '(.((.' + hp(r.choice([2, 3]), 4) + ').))',                     # motif 2097 (.((.[]).))
    'lone_ml': lambda r: '((.' + hp(2, 4) + '.' + hp(3, 4) + '.))',                           # motif 2043 R((.[].[].))
    'lone_hp_loop': lambda r: '(.' + hp(r.choice([2, 3]), 4) + '.(...).)',                    # motif 715 (.[].(...).)
    'tiny_ml': lambda r: '((.(' + hp(2, 4) + '.)).)',                                          # motif 2434 ((.([].)).)
    'pair_bulge': lambda r: '(' + hp(3, 4) + '(....)..)',                                      # motif 863 ([](....)..)
}


def gen_v2gap(rng):
    names = list(V2_MOTIFS)
    k = rng.choice([1, 2, 2, 3])
    parts = []
    for _ in range(k):
        m = V2_MOTIFS[rng.choice(names)](rng)
        parts.append(helix(rng.choice([2, 3, 4]), m) if rng.random() < .6 else m)
    if k == 1:
        inner = parts[0]
        t = '...' + helix(rng.choice([3, 4]), '..' + inner + '...') + '...'
    else:
        t = '..' + helix(rng.choice([3, 4]), ml(parts, [rng.choice([1, 2, 3]) for _ in range(k + 1)])) + '..'
    return 'b', 'v2refuted', t


# ---------- (c) symmetry / register shift ----------
def gen_symmetry(rng):
    k = rng.random()
    if k < 0.35:  # star of identical arms
        arm = hp(rng.choice([3, 4, 5]), rng.choice([4, 5, 6]))
        n = rng.choice([4, 5, 6])
        link = rng.choice([1, 2, 3])
        t = '.' + helix(rng.choice([3, 4, 5]), ml([arm] * n, [link] * (n + 1))) + '.'
    elif k < 0.65:  # repeated identical hairpins in the exterior loop + spacers (register shift)
        arm = hp(rng.choice([4, 5, 6]), rng.choice([3, 4, 6]))
        n = rng.choice([4, 5, 6, 7])
        sp = rng.choice([1, 2, 3, 4])
        t = '.' * sp + ('.' * sp).join([arm] * n) + '.' * sp
    elif k < 0.85:  # nested repeats: helix-loop-helix ladder with identical internal loops (like #52)
        inner = hp(rng.choice([2, 3]), rng.choice([4, 6]))
        il = rng.choice([(2, 2), (3, 3), (6, 6), (1, 1)])
        st = rng.choice([2, 3])
        for _ in range(rng.choice([3, 4, 5, 6])):
            inner = helix(st, '.' * il[0] + inner + '.' * il[1])
        t = '..' + inner + '..'
    else:  # symmetric two-level star (fractal)
        arm = hp(2, rng.choice([3, 4]))
        sub = helix(rng.choice([2, 3]), ml([arm, arm], [1, 1, 1]))
        n = rng.choice([3, 4])
        t = '.' + helix(3, ml([sub] * n, [1] * (n + 1))) + '.'
    return 'c', 'symmetry', t


# ---------- (d) multiloop boost / short-stem junctions ----------
def gen_junction(rng):
    def arm(depth=0):
        st = rng.choice([2, 2, 3, 3, 4])
        if depth < 1 and rng.random() < 0.35:
            nb = rng.choice([2, 3])
            return helix(st, ml([arm(depth + 1) for _ in range(nb)], [rng.choice([0, 0, 1, 1, 2]) for _ in range(nb + 1)]))
        return hp(st, rng.choice([3, 4, 4, 5]))
    nb = rng.choice([3, 4, 4, 5])  # ways = nb + 1 counting the closing stem
    close = rng.choice([2, 3])
    t = '..' + helix(close, ml([arm() for _ in range(nb)], [rng.choice([0, 0, 1, 1, 2]) for _ in range(nb + 1)])) + '..'
    return 'd', 'junction', t


# ---------- (e) crowded landscape ----------
def gen_crowded(rng):
    def node(budget, depth):
        k = rng.random()
        st = rng.choice([2, 3, 3, 4])
        if budget < 14 or depth > 4 or k < 0.25:
            return hp(st, rng.choice([3, 4, 5, 6, 7]))
        if k < 0.6:
            a, b = rng.choice([(1, 1), (2, 1), (1, 3), (0, 1), (1, 0), (2, 2), (3, 1), (0, 2)])
            return helix(st, '.' * a + node(budget - 2 * st - a - b, depth + 1) + '.' * b)
        nb = rng.choice([2, 3])
        return helix(st, ml([node(budget // nb, depth + 1) for _ in range(nb)], [rng.choice([0, 1, 2, 3]) for _ in range(nb + 1)]))
    L = rng.choice([110, 130, 150, 170])
    parts = []
    while sum(map(len, parts)) < L - 20:
        parts.append(node(rng.choice([25, 40, 60]), 0))
    t = '.'.join(parts)
    t = '..' + t + '..'
    return 'e', 'crowded', t


GENS = {'a': gen_razor, 'b': gen_v2gap, 'c': gen_symmetry, 'd': gen_junction, 'e': gen_crowded}


def sample(cat, rng, lo=30, hi=180):
    while True:
        c, f, t = GENS[cat](rng)
        if lo <= len(t) <= hi and valid_target(t):
            return c, f, t


# ================= v2 families: motifs that defeat MFE-guided local search =================
def lp_loop(rng, inner=None):
    """lone pair (or 2-bp stem) closing a large symmetric/asymmetric internal loop around a stem"""
    if inner is None:
        inner = hp(rng.choice([3, 4, 5]), rng.choice([4, 5, 6]))
    a, b = rng.randint(5, 10), rng.randint(5, 10)
    return helix(rng.choice([1, 1, 2]), '.' * a + inner + '.' * b)


def zigzag(rng, steps=None):
    inner = hp(rng.choice([2, 3]), rng.choice([4, 5]))
    for k in range(steps or rng.choice([3, 4, 5])):
        st = rng.choice([1, 1, 2])
        inner = helix(st, inner + '.') if k % 2 == 0 else helix(st, '.' + inner)
    return helix(rng.choice([3, 4]), inner)


def sparse_ml(rng, arms=None):
    arms = arms or [hp(2, 4) if rng.random() < .6 else hp(3, rng.choice([3, 4])) for _ in range(rng.choice([2, 3, 4]))]
    return helix(rng.choice([2, 3]), ml(arms, [rng.randint(2, 9) for _ in range(len(arms) + 1)]))


def chicken(rng):
    return helix(2, '.' + hp(2, 3) + '.' + hp(2, 3) + '...')


def lp_tail(rng):
    inner = hp(rng.choice([3, 4, 5]), rng.choice([4, 5, 6]))
    core = helix(1, '.' * rng.randint(6, 10) + inner + '.' * rng.randint(6, 10))
    if rng.random() < .3:
        core = helix(1, '.' * rng.randint(3, 6) + core + '.' * rng.randint(3, 6))
    return core


def gen_razor2(rng):
    k = rng.random()
    if k < 0.45:
        mods = [lp_tail(rng) for _ in range(rng.choice([1, 1, 2]))]
        t = '.' * rng.randint(3, 8) + ('.' * rng.randint(2, 8)).join(mods) + '.' * rng.randint(8, 25)
        return 'a', 'lp_tail', t
    k = rng.random()
    if k < 0.4:
        t = lp_loop(rng, lp_loop(rng)) if rng.random() < .5 else lp_loop(rng)
        t = helix(rng.choice([3, 4]), '.' * rng.randint(2, 6) + t + '.' * rng.randint(2, 6))
    elif k < 0.7:
        t = helix(3, ml([lp_loop(rng), hp(rng.choice([2, 3]), 4)], [rng.randint(1, 4) for _ in range(3)]))
    else:
        t = helix(rng.choice([2, 3]), '.' * rng.randint(4, 9) + helix(1, '.' * rng.randint(4, 8) + sparse_ml(rng) + '.' * rng.randint(4, 8)) + '.' * rng.randint(4, 9))
    return 'a', 'razor2', '.' * rng.randint(2, 6) + t + '.' * rng.randint(2, 15)


def gen_v2gap2(rng):
    parts = []
    for _ in range(rng.choice([1, 2, 3])):
        m = rng.random()
        parts.append(zigzag(rng) if m < .45 else chicken(rng) if m < .75 else helix(3, V2_MOTIFS[rng.choice(list(V2_MOTIFS))](rng)))
    if len(parts) == 1:
        t = '....' + parts[0] + '....'
    elif rng.random() < .5:
        t = '...' + '..'.join(parts) + '...'
    else:
        t = '..' + helix(3, ml(parts, [rng.randint(1, 3) for _ in range(len(parts) + 1)])) + '..'
    return 'b', 'v2refuted2', t


def gen_symmetry2(rng):
    k = rng.random()
    if k < 0.35:
        mod = lp_tail(rng) if rng.random() < .5 else lp_loop(rng, hp(3, 4))
    elif k < 0.6:
        mod = zigzag(rng, 3)
    elif k < 0.8:
        mod = chicken(rng)
        mod = helix(2, '.' + mod + '.')
    else:
        mod = sparse_ml(rng, [hp(2, 4), hp(2, 4)])
    n = rng.choice([2, 3, 4, 5])
    sp = rng.choice([1, 2, 3, 4])
    if rng.random() < .5:
        t = '.' * 3 + ('.' * sp).join([mod] * n) + '.' * 3
    else:
        t = '..' + helix(3, ml([mod] * n, [sp] * (n + 1))) + '..'
    return 'c', 'symmetry2', t


def gen_junction2(rng):
    nb = rng.choice([3, 4, 4, 5])
    arms = []
    for _ in range(nb):
        r = rng.random()
        arms.append(hp(2, 4) if r < .45 else hp(3, rng.choice([3, 4])) if r < .7 else hp(2, 3) if r < .8 else sparse_ml(rng, [hp(2, 4), hp(3, 4)]))
    link = [rng.choice([0, 1, 1, 2, 3, 5, 7]) for _ in range(nb + 1)]
    t = '..' + helix(rng.choice([2, 3]), ml(arms, link)) + '..' + '.' * rng.randint(0, 12)
    return 'd', 'junction2', t


def gen_crowded2(rng):
    L = rng.choice([120, 140, 160, 175])
    parts = []
    makers = [lambda: lp_tail(rng), lambda: lp_loop(rng), lambda: zigzag(rng), lambda: sparse_ml(rng), lambda: chicken(rng),
              lambda: hp(rng.choice([2, 3]), rng.choice([3, 4, 5])), lambda: helix(3, '.' + hp(2, 4) + '..' + hp(2, 4) + '.')]
    while sum(map(len, parts)) < L - 25:
        parts.append(rng.choice(makers)())
    t = ''.join(p + '.' * rng.randint(0, 3) for p in parts)
    return 'e', 'crowded2', '...' + t + '.' * rng.randint(3, 10)


GENS2 = {'a': gen_razor2, 'b': gen_v2gap2, 'c': gen_symmetry2, 'd': gen_junction2, 'e': gen_crowded2}


def sample2(cat, rng, lo=30, hi=180):
    while True:
        c, f, t = GENS2[cat](rng)
        if lo <= len(t) <= hi and valid_target(t):
            return c, f, t


if __name__ == '__main__':
    import sys
    rng = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
    for cat in sys.argv[1]:
        for _ in range(int(sys.argv[3]) if len(sys.argv) > 3 else 5):
            print(*(sample2 if len(sys.argv) > 4 else sample)(cat, rng))

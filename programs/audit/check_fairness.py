"""Test of Lemma 9 of PROOF.md on the clauses that emit2.py really writes.  No solver; standard library only.
(1) Gadgets: for every input the auxiliary values named in the lemma satisfy every clause exactly when the condition holds.
(2) Whole formula at n = 10: the published 9-colouring (so k = 9 and two colours missing per triple) satisfies every clause of every
    group; after each planted change it must violate some clause."""
import itertools, os, random, sys
import emit2
HERE = os.path.dirname(os.path.abspath(__file__)); FAIL = []
def req(c, m):
    print("ok  " if c else "FAIL", m)
    if not c: FAIL.append(m)
def counter_values(x, b): return [sum(x[:i]) >= j for i in range(1, len(x)) for j in range(1, b + 1)]        # reg(i,j)
def parity_values(x): return [sum(x[:j + 1]) % 2 == 1 for j in range(1, len(x))]                               # p_2, p_3, ...
sat = lambda cl, val: all(any(val[abs(l) - 1] == (l > 0) for l in c) for c in cl)
def gadget(kind, x, b=1):
    n = len(x); xs = list(range(1, n + 1)); fr = emit2.Fresh(n)
    cl = {"atmost": lambda: emit2.at_most(xs, b, fr), "exactly": lambda: emit2.exactly(xs, b, fr), "one": lambda: emit2.exactly_one(xs, fr), "even": lambda: emit2.even(xs, fr)}[kind]()
    aux = [] if fr.next == n + 1 else parity_values(x) if kind == "even" else counter_values(x, b)
    assert len(aux) == fr.next - n - 1
    return sat(cl, list(x) + aux)
bad = cases = 0
for n in range(1, 10):
    for x in itertools.product([False, True], repeat=n):
        s = sum(x)
        for b in range(n + 1): bad += (gadget("atmost", x, b) != (s <= b)) + (gadget("exactly", x, b) != (s == b)); cases += 2
        bad += (gadget("one", x) != (s == 1)) + (gadget("even", x) != (s % 2 == 0)); cases += 2
req(bad == 0, f"gadgets, up to 9 inputs: {cases} cases, {bad} wrong")
random.seed(1); bad = cases = 0
for kind, n, b in [("atmost", 210, c) for c in (26, 27, 28)] + [("exactly", 180, 26)] + [("exactly", 210, c) for c in (27, 28, 29, 30)] + [("exactly", 30, 1), ("exactly", 30, 3)]:
    for s in (0, b - 1, b, b + 1, n):
        on = set(random.sample(range(n), s)); bad += gadget(kind, [i in on for i in range(n)], b) != (s <= b if kind == "atmost" else s == b); cases += 1
req(bad == 0, f"gadgets, sizes used in the proof: {cases} cases, {bad} wrong")

V = emit2.lex_subsets(10, 4); T = emit2.lex_subsets(10, 3); vi = {v: i for i, v in enumerate(V)}; ti = {t: i for i, t in enumerate(T)}
s = "".join(open(os.path.join(HERE, "..", "colourings", "J10_4_nine_colours_colex.txt")).read().split())
col = {vi[v]: int(ch) for v, ch in zip(sorted(V, key=lambda t: t[::-1]), s)}
size = lambda c, i: sum(1 for q in c if c[q] == i)
order = sorted(set(col.values()), key=lambda i: -size(col, i)); new = {order[0]: 7, order[1]: 8}                  # two classes of 30 -> colours 7 and 8
star = [vi[t] for t in V if t[:3] == (0, 1, 2)]; free = [q for q in star if col[q] not in new]
for q in free: new[col[q]] = len(new) - 2
for i in order:
    if i not in new: new[i] = len(new) - 2
col = {q: new[i] for q, i in col.items()}; assert sorted(new.values()) == list(range(9))
spec = {"kind": "colouring", "n": 10, "w": 4, "k": 9, "groups": [{"type": "alo"}, {"type": "edge"}, {"type": "mdef"}, {"type": "miss", "exactly": 2}, {"type": "parity", "want": 0},
        {"type": "cap", "colours": list(range(7)), "bound": max(size(col, i) for i in range(7))}, {"type": "pin", "units": [[q, i] for q, i in sorted(col.items()) if i >= 7]}, {"type": "star", "units": [[q, col[q]] for q in free]}]}
def value(c, sp):
    val = [c[q] == i for q in range(210) for i in range(9)]
    M = [[not any(c[vi[tuple(sorted(t + (x,)))]] == i for x in range(10) if x not in t) for i in range(9)] for t in T]
    val += [m for row in M for m in row]
    for g in sp["groups"]:                                                                                        # auxiliaries, in the order of allocation
        if g["type"] == "miss":
            for row in M: val += counter_values(row, 2)
        if g["type"] == "parity":
            for x, y in itertools.combinations(range(10), 2):
                for i in range(9): val += parity_values([M[ti[tuple(sorted((x, y, z)))]][i] for z in range(10) if z not in (x, y)])
        if g["type"] == "cap":
            for i in g["colours"]: val += counter_values([c[q] == i for q in range(210)], g["bound"])
    return val
def holds(c, sp):
    cl, top = emit2.colouring(sp); v = value(c, sp); assert len(v) == top; return sat(cl, v)
cap = spec["groups"][5]["bound"]
req(holds(col, spec), f"published 9-colouring satisfies all clauses (classes {[size(col, i) for i in range(9)]}, cap {cap}, 60 pins, {len(free)} star units)")
c2 = dict(col); q = next(q for q in range(210) if col[q] < 7 and q not in free); c2[q] = (col[q] + 1) % 7; req(not holds(c2, spec), "planted: one block recoloured is refused")
sp2 = dict(spec, groups=[dict(g, bound=cap - 1) if g["type"] == "cap" else g for g in spec["groups"]]); req(not holds(col, sp2), "planted: cap one lower is refused")
sp3 = dict(spec, groups=[dict(g, units=[[free[0], col[free[1]]]] + g["units"][1:]) if g["type"] == "star" else g for g in spec["groups"]]); req(not holds(col, sp3), "planted: wrong star colour is refused")
print("RESULT", "ALL CHECKS PASS" if not FAIL else "FAILED"); sys.exit(1 if FAIL else 0)

"""Second, separate recomputation of every list and of every 'audit' statement of PROOF.md (sections 4, 6, 7, 9).
Method differs from audit/d_lists.py: no sweep over 10!; orbits by breadth-first search with two generators of Sym(10),
stabilisers by Schreier generators.  The four packings S, M27, S#, R# are read from the text of PROOF.md, not from the specs.
Imports nothing of the other programs.  Reads archive/spec/*.json only for the pinned blocks, and archive/lists/* only to compare.
usage: own_lists.py [archive dir]        writes own_lists.pickle (used by own_emit.py)"""
import sys, os, re, json, gzip, itertools, pickle, time
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
A = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "archive")
PROOF = os.path.join(ROOT, "PROOF.md")
t0 = time.time(); BAD = []
def say(ok, msg):
    print(f"[{time.time()-t0:6.1f}s]", "ok  " if ok else "FAIL", msg, flush=True)
    if not ok: BAD.append(msg)

V = list(itertools.combinations(range(10), 4)); VI = {v: i for i, v in enumerate(V)}
T = list(itertools.combinations(range(10), 3)); TI = {t: i for i, t in enumerate(T)}
TR = [[TI[t] for t in itertools.combinations(v, 3)] for v in V]            # the 4 triples of a block
NB = [[b for b in range(210) if len(set(V[a]) & set(V[b])) == 3] for a in range(210)]
NBM = [sum(1 << b for b in nb) for nb in NB]
def mask(P):
    m = 0
    for q in P: m |= 1 << q
    return m
def bits(m): return [q for q in range(210) if m >> q & 1]
def is_packing(m): return all(not (NBM[q] & m) for q in bits(m))
def addable(m): return [q for q in range(210) if not (m >> q & 1) and not (NBM[q] & m)]
def leave(m):
    c = set()
    for q in bits(m): c.update(TR[q])
    return set(range(120)) - c
def table(p): return [VI[tuple(sorted(p[x] for x in v))] for v in V]         # action of a point permutation on block indices
def act(tab, m):
    r = 0
    for q in bits(m): r |= 1 << tab[q]
    return r
def mul(a, b): return tuple(a[b[x]] for x in range(10))                     # a after b
def inv(p):
    r = [0] * 10
    for i, x in enumerate(p): r[x] = i
    return tuple(r)
ID = tuple(range(10)); G1 = (1, 0, 2, 3, 4, 5, 6, 7, 8, 9); G2 = (1, 2, 3, 4, 5, 6, 7, 8, 9, 0)
GEN = [(g, table(g)) for g in (G1, G2)]

def orbit(m):
    """All images of m under Sym(10), with rep[u] a permutation taking m to u."""
    rep = {m: ID}; todo = [m]
    while todo:
        nxt = []
        for u in todo:
            for g, tab in GEN:
                w = act(tab, u)
                if w not in rep: rep[w] = mul(g, rep[u]); nxt.append(w)
        todo = nxt
    return rep
def stabiliser(m, rep):
    """Schreier generators, then closure.  Size must be 10!/|orbit|."""
    want = 3628800 // len(rep); gens = set()
    grp = {ID}
    for u in rep:
        for g, tab in GEN:
            s = mul(inv(rep[act(tab, u)]), mul(g, rep[u]))
            if s in grp: continue
            gens.add(s)
            todo = list(grp); grp = set(grp)                                 # closure under the enlarged generator set
            front = list(grp)
            while front:
                new = []
                for a in front:
                    for h in gens:
                        b = mul(h, a)
                        if b not in grp: grp.add(b); new.append(b)
                front = new
            if len(grp) == want: break
        if len(grp) == want: break
    assert len(grp) == want and all(act(table(p), m) == m for p in grp)
    return sorted(grp)

# ---- the four packings, from the text of PROOF.md
txt = open(PROOF).read()
def printed(name, k):
    mm = re.search(r"^" + re.escape(name) + r"\s+((?:\d{4}\s+){" + str(k) + "})", txt, re.M)
    return mask(VI[tuple(int(ch) for ch in w)] for w in mm.group(1).split())
S, M27, SS, RS = printed("S", 30), printed("M27", 27), printed("S♯", 30), printed("R♯", 30)

# ---- Fact A without a formula: all SQS by own search (always branch on the uncovered triple with fewest candidates)
ST = [[q for q in range(210) if t in TR[q]] for t in range(120)]
SQS = set()
def search(m, cov):
    if len(cov) == 120: SQS.add(m); return
    best = None
    for t in range(120):
        if t in cov: continue
        c = [q for q in ST[t] if not any(u in cov for u in TR[q])]
        if best is None or len(c) < len(best): best = c
        if len(c) <= 1: break
    for q in best: search(m | 1 << q, cov | set(TR[q]))
search(0, frozenset())
say(len(SQS) == 2520, f"own search: {len(SQS)} SQS (text: 2520)")
lst = [mask(int(x) for x in l.split()) for l in open(os.path.join(A, "lists", "sqs_all.txt")) if l.strip()]
say(len(lst) == 2520 and set(lst) == SQS, "sqs_all.txt has 2520 lines and is the set of all SQS")
repS = orbit(S); say(S in SQS and set(repS) == SQS, "S is an SQS and its images are all SQS (Fact A)")
AUTS = stabiliser(S, repS); say(len(AUTS) == 1440, f"|Aut(S)| = {len(AUTS)}")
TAUTS = [table(p) for p in AUTS]
spec = {}
for s in SQS: spec[bin(s & S).count("1")] = spec.get(bin(s & S).count("1"), 0) + 1
say(1 not in spec and 3 not in spec, f"common blocks with S: {dict(sorted(spec.items()))} (Fact B)")

# ---- M27
say(bin(M27).count("1") == 27 and is_packing(M27) and not addable(M27), "M27 is a maximal packing with 27 blocks")
repM = orbit(M27); say(len(repM) == 453600, f"M27 has {len(repM)} images")
ol = [mask(int(x) for x in l.split()) for l in gzip.open(os.path.join(A, "lists", "m27_orbit.txt.gz"), "rt") if l.strip()]
say(len(ol) == 453600 and set(ol) == set(repM), "m27_orbit.txt has 453,600 lines and is the set of images of M27")
AUTM = stabiliser(M27, repM); say(len(AUTM) == 8, f"|Aut(M27)| = {len(AUTM)}")
TAUTM = [table(p) for p in AUTM]

# ---- pins of a specification
def pins(tag, d=None):
    d = d or json.load(open(os.path.join(A, "spec", tag + ".json")))
    g = [x for x in d["groups"] if x["type"] == "pin"]; assert len(g) == 1
    u = g[0]["units"]; assert len({q for q, i in u}) == len(u) and {i for q, i in u} == {6, 7}
    return mask(q for q, i in u if i == 7), mask(q for q, i in u if i == 6)
def one_star_block(m): return sum(1 for q in range(7) if m >> q & 1) == 1     # blocks 0..6 are the star of 012
assert [V[q][:3] for q in range(7)] == [(0, 1, 2)] * 7 and all(V[q][:3] != (0, 1, 2) for q in range(7, 210))
OUT = {"S": S, "M27": M27, "SS": SS, "RS": RS, "pins": {}}

# ---- section 9: two disjoint SQS
say(SS in SQS and RS in SQS and not SS & RS, "S# and R# are disjoint SQS")
AUTSS = stabiliser(SS, orbit(SS)); dis = {s for s in SQS if not s & SS}
say(len(dis) == 144 and {act(table(p), RS) for p in AUTSS} == dis, f"{len(dis)} SQS disjoint from S#, all images of R# under Aut(S#)")
d = json.load(open(os.path.join(A, "spec", "F30_completeness.json")))
p7, p6 = pins("F30", d["base"]); say(p6 == SS and p7 == RS, "pins of the base G: colour 6 = S#, colour 7 = R# (as printed)")
say([g["type"] for g in d["base"]["groups"]] == ["alo", "edge", "mdef", "miss", "parity", "pin", "star"], "G has no cap group")
OUT["pins"]["G"] = (p7, p6)
seven = [VI[tuple(int(c) for c in w)] for w in "0345 1345 3456 3457 3458 0346 2346".split()]
say(d["split_verts"] == seven, "the seven blocks of Lemma 11 are the split blocks of the archive, in this order")
free345 = [q for q in ST[TI[(3, 4, 5)]] if not (SS | RS) >> q & 1]; free346 = [q for q in ST[TI[(3, 4, 6)]] if not (SS | RS) >> q & 1]
say(sorted(seven[:5]) == free345 and set(seven[5:]) < set(free346) and all(NBM[q] & SS and NBM[q] & RS for q in seven), "Lemma 11: each of the seven is adjacent to a block of S# and of R#")
proper = [c for c in itertools.product(range(6), repeat=7) if all(c[a] != c[b] for a in range(7) for b in range(a) if seven[b] in NB[seven[a]])]
say(len(proper) == 11520, f"Lemma 12 by brute force over 6^7: {len(proper)}")
cubes = [tuple(int(x) for x in l.split()) for l in open(os.path.join(A, "lists", "cubes.txt")) if l.strip()]
say(len(cubes) == 21600 == len(set(cubes)) and set(proper) <= set(cubes), "cubes.txt: 21,600 different lines, all 11,520 proper ones among them")
OUT["seven"] = seven; OUT["proper"] = proper; OUT["cubes"] = cubes

# ---- section 7
def to_anchor(tag, anchor, rep):
    """pins (p7, p6) -> tau(p6) for a permutation tau with tau(p7) = anchor; checks the star condition of Lemma 10."""
    p7, p6 = pins(tag); OUT["pins"][tag] = (p7, p6)
    if p7 not in rep: say(False, tag + ": colour 7 is not an image of the anchor"); return None
    if not (one_star_block(p7) and one_star_block(p6) and not p7 & p6): say(False, tag + ": star or disjointness")
    return act(table(inv(rep[p7])), p6)
P = to_anchor("s28_0", S, repS)
d2 = {s & ~S for s in SQS if bin(s & S).count("1") == 2}
say(len(d2) == 720 and {act(t, P) for t in TAUTS} == d2, f"s = 28: {len(d2)} sets S'\\S, one orbit of Aut(S), the pinned one among them")
D27 = {u for u in repM if not u & S}; seen = set(); ov = 0
for j in range(23):
    P = to_anchor(f"s27_{j}", S, repS); o = {act(t, P) for t in TAUTS}; ov += bool(o & seen); seen |= o
say(len(D27) == 24480 and seen == D27 and ov == 0, f"s = 27: {len(D27)} images of M27 without a block of S = 23 orbits of Aut(S)")
seen = set(); ov = 0; hyp = True; P26 = []
for j in range(93):
    P = to_anchor(f"s26_{j}", S, repS); P26.append(P)
    hyp &= bin(P).count("1") == 26 and is_packing(P) and not P & S and all(S >> q & 1 for q in addable(P))
    o = {act(t, P) for t in TAUTS}; ov += bool(o & seen); seen |= o
rl = [mask(int(x) for x in l.split()) for l in open(os.path.join(A, "lists", "rm26_members.txt")) if l.strip()]
say(hyp, "s = 26: the 93 packings satisfy the hypothesis of Fact E")
say(len(rl) == 111060 and set(rl) == seen and ov == 0, f"rm26_members.txt: 111,060 lines = union of the 93 orbits of Aut(S) ({len(seen)})")
say(not any(os.path.exists(os.path.join(A, "spec", x + ".json")) for x in ("s26_93", "s27_23", "s28_1", "caseII_540")), "no further members of the families")

# ---- section 6
LM = leave(M27); say(len(LM) == 12, "M27 leaves 12 triples")
PART = {u for u in repM if not u & M27 and not leave(u) & LM}
say(len(PART) == 8080, f"M27 has {len(PART)} partners")
cover = set(); bad = 0; swaps_needed = 0
for j in range(540):
    C = to_anchor(f"caseII_{j}", M27, repM)
    if C not in PART: bad += 1; continue
    direct = {act(t, C) for t in TAUTM}                                      # sigma fixes M27
    D = act(table(inv(repM[C])), M27)                                        # sigma maps C to M27, M27 to D
    swapped = {act(t, D) for t in TAUTM}
    swaps_needed += not (swapped <= direct); cover |= direct | swapped
say(bad == 0 and cover == PART, f"case II: the 540 pairs reach all partners ({len(cover)} of 8080); pairs whose exchange gives new partners: {swaps_needed}")
nosw = set()
for j in range(540): nosw |= {act(t, act(table(inv(repM[OUT['pins'][f'caseII_{j}'][0]])), OUT['pins'][f'caseII_{j}'][1])) for t in TAUTM}
print(f"         (without exchanging the two members the 540 pairs reach {len(nosw)} of 8080 partners)")
# every pair of classes of case II covers a common triple
say(all(len(leave(u) | LM) < 120 for u in PART), "every partner covers a triple that M27 covers")

OUT["sqs"] = sorted(SQS); OUT["m27orbit"] = sorted(repM); OUT["rm26"] = sorted(seen)
pickle.dump(OUT, open(os.path.join(HERE, "own_lists.pickle"), "wb"))
print("RESULT", "ALL OWN CHECKS PASS" if not BAD else f"FAILED {BAD}"); sys.exit(1 if BAD else 0)

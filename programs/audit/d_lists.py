"""The lists that enter as input, and the content of every specification, recomputed (numpy sweep over all 10! permutations;
own exact-cover enumeration).  Reads only spec/*.json and lists/*.  usage: d_lists.py [archive dir]   (default ../archive)"""
import sys, os, json, glob, gzip, hashlib, itertools, time
import numpy as np
A = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "archive"); t0 = time.time()
def log(*a): print(f"[{time.time()-t0:6.1f}s]", *a, flush=True)
FAIL = []
def req(cond, msg):
    if not cond: FAIL.append(msg); log("FAIL:", msg)
V = list(itertools.combinations(range(10), 4)); VI = {v: i for i, v in enumerate(V)}
T = list(itertools.combinations(range(10), 3))
ADJ = [[b for b in range(210) if len(set(V[a]) & set(V[b])) == 3] for a in range(210)]
def is_packing(P): P = set(P); return all(b not in P for a in P for b in ADJ[a])
def cov(P): return {t for q in P for t in itertools.combinations(V[q], 3)}
def addable(P):
    Ps = set(P); return [b for b in range(210) if b not in Ps and not any(x in Ps for x in ADJ[b])]
def mask4(P):
    w = [0, 0, 0, 0]
    for q in P: w[q >> 6] |= 1 << (q & 63)
    return tuple(w)
def idxs(blocks): return sorted(VI[tuple(b)] for b in blocks)

# ---- all permutations and the action on packings
PERM = np.array(list(itertools.permutations(range(10))), dtype=np.uint8)          # 10! x 10
LUT = np.zeros(1024, dtype=np.int16)
for v, i in VI.items(): LUT[sum(1 << x for x in v)] = i
POW = (1 << PERM.astype(np.int32))                                                 # 2^p[x]
def images(P):
    """rows: image of packing P under every permutation, as 4 uint64 words (bitmask over the 210 vertices)."""
    out = np.zeros((len(PERM), 4), dtype=np.uint64)
    for q in P:
        a, b, c, d = V[q]
        idx = LUT[POW[:, a] | POW[:, b] | POW[:, c] | POW[:, d]].astype(np.int64)
        word = idx >> 6; bit = np.left_shift(np.uint64(1), (idx & 63).astype(np.uint64))
        for w in range(4):
            out[:, w] |= np.where(word == w, bit, np.uint64(0))
    return out
def rows_set(arr): return set(map(tuple, np.unique(arr, axis=0).tolist()))
def apply(p, P): return sorted(VI[tuple(sorted(p[x] for x in V[q]))] for q in P)
def inv(p):
    r = [0] * 10
    for i, x in enumerate(p): r[x] = i
    return r

# ---- 1. SQS(10): own exact cover
star = {t: [VI[tuple(sorted(t + (x,)))] for x in range(10) if x not in t] for t in T}
vt = [list(itertools.combinations(v, 3)) for v in V]
sols = []
def rec(chosen, covered):
    if len(covered) == 120: sols.append(tuple(sorted(chosen))); return
    t = next(t for t in T if t not in covered)
    for q in star[t]:
        if not any(u in covered for u in vt[q]):
            rec(chosen + [q], covered | set(vt[q]))
rec([], frozenset())
SQS = set(sols); log("own enumeration: SQS(10) count", len(SQS))
lst = [tuple(int(x) for x in l.split()) for l in open(os.path.join(A, "lists", "sqs_all.txt")) if l.strip()]
req(len(SQS) == 2520, "SQS count 2520")
req(all(len(l) == 30 for l in lst) and set(lst) == SQS and len(lst) == 2520, "sqs_all.txt equals own list, every line 30 blocks")

spec = lambda tag: json.load(open(os.path.join(A, "spec", tag + ".json")))
# ---- ADDED: headers of the packing specifications, and each blocking list is the file named, with the checksum named
def packing_header(tag, blocks_all, listfile):
    sp = spec(tag); req(sp["kind"] == "packing" and sp["n"] == 10 and sp["w"] == 4 and (sp["blocks"] == "all") == blocks_all, tag + ": header")
    bl = [g for g in sp["groups"] if g["type"] == "blocking"]
    req(len(bl) == (listfile is not None), tag + ": number of blocking groups")
    for g in bl:
        p = os.path.join(A, "lists", listfile); data = open(p, "rb").read() if os.path.exists(p) else gzip.open(p + ".gz", "rb").read()
        req("sets" not in g and g["file"] == "../lists/" + listfile and hashlib.sha256(data).hexdigest() == g["sha256"], tag + ": blocking list and checksum")
for a in (("sqs_exhaustion", True, "sqs_all.txt"), ("sqs_int1", True, None), ("sqs_int3", True, None), ("A_A4_b28", True, None), ("A_A4_b29", True, None),
          ("A_A2", True, "m27_orbit.txt"), ("A_A2p", True, "m27_orbit.txt"), ("A_A3", True, "m27_through_0124.txt"), ("E26", False, "rm26_members.txt")): packing_header(*a)
def pinned(sp):
    g = [g for g in sp["groups"] if g["type"] == "pin"]; assert len(g) == 1
    d = {}
    for q, i in g[0]["units"]: d.setdefault(i, []).append(q)
    req(len(g[0]["units"]) == len({q for q, i in g[0]["units"]}), "pin units distinct vertices")
    return {i: sorted(v) for i, v in d.items()}
def std_groups(sp, cap, tag):
    ty = [g["type"] for g in sp["groups"]]
    want = ["alo", "edge", "mdef", "miss", "parity"] + (["cap"] if cap else []) + ["pin", "star"]
    req(ty == want and sp["n"] == 10 and sp["w"] == 4 and sp["k"] == 8 and sp["kind"] == "colouring", f"{tag}: groups {ty}")
    g = {g["type"]: g for g in sp["groups"]}
    req(g["miss"]["exactly"] == 1 and g["parity"]["want"] == 0, f"{tag}: miss/parity parameters")
    if cap: req(g["cap"]["colours"] == [0, 1, 2, 3, 4, 5] and g["cap"]["bound"] == cap, f"{tag}: cap")
    pin = pinned(sp); req(set(pin) == {6, 7}, f"{tag}: pinned colours 6,7")
    pv = set(pin[6]) | set(pin[7])
    st = star[(0, 1, 2)]
    req(len(set(st) & set(pin[6])) == 1 and len(set(st) & set(pin[7])) == 1, f"{tag}: star(0,1,2) has one block of each pinned class")
    su = g["star"]["units"]
    req([list(u) for u in su] == [[q, i] for i, q in enumerate(sorted(set(st) - pv))] and len(su) == 5, f"{tag}: star units")      # ADDED: exactly 0,1,2,3,4 in lexicographic order
    req(is_packing(pin[6]) and is_packing(pin[7]) and not set(pin[6]) & set(pin[7]), f"{tag}: pinned classes are disjoint packings")
    return pin

# ---- 2. S, Aut(S), spectrum
S0 = idxs(spec("E26")["derivation"]["S"]); req(tuple(S0) in SQS, "E26 S is an SQS")
imS = images(S0); mS = np.array(mask4(S0), dtype=np.uint64)
autS = np.nonzero((imS == mS).all(axis=1))[0]
log("|Aut(S)| =", len(autS), " orbit of S:", len(np.unique(imS, axis=0)))
req(len(autS) == 1440 and len(np.unique(imS, axis=0)) == 2520, "Aut(S)=1440, one orbit of 2520")
AUT = PERM[autS]
spectrum = {}
for s in SQS: spectrum[len(set(s) & set(S0))] = spectrum.get(len(set(s) & set(S0)), 0) + 1
log("intersection spectrum with S:", dict(sorted(spectrum.items())))
req(1 not in spectrum and 3 not in spectrum, "spectrum avoids 1 and 3")
def aut_orbit(P):
    return {tuple(apply(p, P)) for p in AUT.tolist()}
req(spec("E26")["blocks"] == [q for q in range(210) if q not in set(S0)], "E26 block list = V minus S")
for tag, b in (("sqs_int1", 1), ("sqs_int3", 3)):
    sp = spec(tag); g = sp["groups"]
    req([x["type"] for x in g] == ["packing", "exactly", "exactly_on"] and g[1]["bound"] == 30 and g[2]["bound"] == b and idxs(g[2]["blocks"]) == S0 and sp["blocks"] == "all", tag)      # ADDED: S itself, not only some SQS
g = spec("sqs_exhaustion")["groups"]; req([x["type"] for x in g] == ["packing", "exactly", "blocking"] and g[1]["bound"] == 30, "sqs_exhaustion groups")

# ---- 3. M27 and its orbit
M27 = idxs(spec("A_A2")["derivation"]["M27"])
req(len(M27) == 27 and is_packing(M27) and not addable(M27), "M27 is a maximal 27-packing")
imM = images(M27); orbM = np.unique(imM, axis=0); mM = np.array(mask4(M27), dtype=np.uint64)
autM = np.nonzero((imM == mM).all(axis=1))[0]
log("M27 orbit", len(orbM), "|Aut(M27)|", len(autM))
req(len(orbM) == 453600 and len(autM) == 8, "M27 orbit 453600, Aut 8")
ORB = set(map(tuple, orbM.tolist()))
ol = [[int(x) for x in l.split()] for l in gzip.open(os.path.join(A, "lists", "m27_orbit.txt.gz"), "rt") if l.strip()]
req(len(ol) == 453600 and all(len(l) == 27 for l in ol) and {mask4(l) for l in ol} == ORB, "m27_orbit list = own orbit, each line 27 blocks")
tl = [[int(x) for x in l.split()] for l in open(os.path.join(A, "lists", "m27_through_0124.txt")) if l.strip()]
b0124 = VI[(0, 1, 2, 4)]
thr = {mask4(l) for l in ol if b0124 in l}
req(len(tl) == 58320 and all(len(l) == 27 for l in tl) and {mask4(l) for l in tl} == thr, "m27_through_0124 = orbit members through the block; 58320")
log("gate A lists equal own orbit; members through (0,1,2,4):", len(thr))
for tag, b, extra in (("A_A4_b28", 28, []), ("A_A4_b29", 29, []), ("A_A2", 27, ["unit", "blocking"]), ("A_A2p", 27, ["unit", "blocking"]), ("A_A3", 27, ["unit", "blocking"])):
    sp = spec(tag); g = sp["groups"]
    req(sp["blocks"] == "all" and [x["type"] for x in g] == ["packing", "exactly", "maximality"] + extra and g[1]["bound"] == b, tag + " groups")
g = spec("A_A2")["groups"]; req(g[3]["blocks"] == [[0, 1, 2, 4]] and g[3]["sign"] == 1 and "m27_orbit" in g[4]["file"], "A2 unit/blocking")
g = spec("A_A2p")["groups"]; req(sorted(map(tuple, g[3]["blocks"])) == [(0, 1, 2, x) for x in range(3, 10)] and g[3]["sign"] == -1 and "m27_orbit" in g[4]["file"], "A2p")
# decode orbit rows into index lists once
def unmask(row): return [w * 64 + b for w in range(4) for b in range(64) if (row[w] >> b) & 1]

# ---- 4. s = 30
sp = spec("F30_completeness"); base = sp["base"]
pin = std_groups(base, None, "F30_base")
S6, S7 = pin[6], pin[7]
if os.path.exists(os.path.join(A, "spec", "F30_base.json")): req(base == spec("F30_base"), "ADDED: base of F30_completeness equals F30_base.json")
else: log("F30_base.json not in this package; the base inside F30_completeness is checked")
req(tuple(S6) in SQS and tuple(S7) in SQS, "F30 pins are two SQS")
im6 = images(S6); st6 = np.nonzero((im6 == np.array(mask4(S6), dtype=np.uint64)).all(axis=1))[0]
orb7 = {tuple(apply(p, S7)) for p in PERM[st6].tolist()}
disj6 = {s for s in SQS if not set(s) & set(S6)}
log("s=30: SQS disjoint from pinned S:", len(disj6), " Aut-orbit of pinned S2:", len(orb7))
req(orb7 == disj6 and len(disj6) == 144, "s=30 coverage: the pinned partner's orbit is all 144 disjoint SQS")
# cubes: direct completeness
sv = sp["split_verts"]; cubes = [tuple(int(x) for x in l.split()) for l in open(os.path.join(A, "lists", "cubes.txt")) if l.strip()]
pv = set(S6) | set(S7)
s345 = [q for q in star[(3, 4, 5)] if q not in pv]; s346 = [q for q in star[(3, 4, 6)] if q not in pv]
req(sorted(sv[:5]) == sorted(s345) and set(sv[5:]) <= set(s346) and len(set(sv)) == 7, "split vertices: 5 free of star(3,4,5), 2 free of star(3,4,6)")
want = {a + b for a in itertools.permutations(range(6), 5) for b in itertools.permutations(range(6), 2)}
req(set(cubes) == want and len(cubes) == 21600, "cube list = all injective colourings of the two stars' split vertices from colours 0..5")
log("s=30: cube list is exactly the", len(want), "injective tuples (completeness by direct count, no solver)")
g = sp["groups"]; req([x["type"] for x in g] == ["core", "block_cubes"], "completeness groups")

# ---- helper: bring a spec's pinned pair back with rho^-1
def back(sp, tag, anchor, anchor_name):
    pin = pinned(sp); rho = sp["derivation"]["rho"]
    req(sorted(rho) == list(range(10)), tag + ": rho is a permutation")
    for cand in (inv(rho), rho):
        a = apply(cand, pin[7])
        if a == anchor: return apply(cand, pin[6])
    req(False, f"{tag}: pinned class 7 is not the image of {anchor_name} under rho"); return None

# ---- 5. s = 28
sp = spec("s28_0"); std_groups(sp, 28, "s28_0"); P = back(sp, "s28_0", S0, "S")
d2 = {tuple(sorted(set(s) - set(S0))) for s in SQS if len(set(s) & set(S0)) == 2}
ob = aut_orbit(P)
log("s=28: differences S'\\S with |S cap S'|=2:", len(d2), " Aut(S)-orbit of the pinned one:", len(ob))
req(len(P) == 28 and ob == d2 and len(d2) == 720, "s=28 coverage")

# ---- 6. s = 27
D27 = [tuple(unmask(r)) for r in orbM.tolist() if not any(r[w] & int(mS[w]) for w in range(4))]
D27s = set(D27); log("s=27: copies of M27 disjoint from S:", len(D27s))
seen = set(); sizes = []
for j in range(23):
    sp = spec(f"s27_{j}"); std_groups(sp, 27, f"s27_{j}"); P = back(sp, f"s27_{j}", S0, "S")
    o = aut_orbit(P); req(not (o & seen), f"s27_{j} orbit overlaps an earlier one"); seen |= o; sizes.append(len(o))
log("s=27: orbit sizes of the 23 pinned packings:", sizes, "sum", sum(sizes))
req(seen == D27s and len(D27s) == 24480, "s=27 coverage: union of 23 orbits = all 24480 copies disjoint from S")
req(not os.path.exists(os.path.join(A, "spec", "s27_23.json")) and not os.path.exists(os.path.join(A, "spec", "s26_93.json")) and not os.path.exists(os.path.join(A, "spec", "caseII_540.json")), "family sizes 23/93/540")

# ---- 7. s = 26
seen = set(); types = {}
Sset = set(S0)
for j in range(93):
    sp = spec(f"s26_{j}"); std_groups(sp, 26, f"s26_{j}"); P = back(sp, f"s26_{j}", S0, "S")
    req(len(P) == 26 and not set(P) & Sset, f"s26_{j} size/disjoint")
    ad = addable(P); req(all(b in Sset for b in ad), f"s26_{j} is S-relative-maximal"); types[len(ad)] = types.get(len(ad), 0) + 1
    o = aut_orbit(P); req(not (o & seen), f"s26_{j} overlaps"); seen |= o
rl = [tuple(int(x) for x in l.split()) for l in open(os.path.join(A, "lists", "rm26_members.txt")) if l.strip()]
log("s=26: union of the 93 Aut(S)-orbits:", len(seen), " rm26_members lines:", len(rl), " addable-count types:", types)
req(all(len(l) == 26 for l in rl) and set(rl) == seen and len(rl) == 111060, "rm26_members = union of the orbits of the 93 pinned packings; every line 26 blocks")
g = spec("E26")["groups"]; req([x["type"] for x in g] == ["packing", "exactly", "maximality", "blocking"] and g[1]["bound"] == 26 and "rm26_members" in g[3]["file"], "E26 groups")

# ---- 8. case II
LM = set(T) - cov(M27); req(len(LM) == 12, "M27 leave 12")
covmask = {}
partners = []
for r in orbM.tolist():
    if any(r[w] & int(mM[w]) for w in range(4)): continue
    C = unmask(r)
    if (set(T) - cov(C)) & LM: continue
    partners.append(tuple(C))
PS = set(partners); log("case II: partners of M27 (block- and leave-disjoint copies):", len(PS))
req(len(PS) == 8080, "8080 partners")
AUTM = PERM[autM].tolist()
rowkey = {}
# index of a permutation taking M27 to a given copy: sort image rows once
order = np.lexsort(imM.T[::-1]); sorted_rows = imM[order]
def perm_to(C):
    m = np.array(mask4(C), dtype=np.uint64)
    lo, hi = 0, len(sorted_rows)
    key = tuple(m.tolist())
    while lo < hi:
        mid = (lo + hi) // 2
        if tuple(sorted_rows[mid].tolist()) < key: lo = mid + 1
        else: hi = mid
    assert tuple(sorted_rows[lo].tolist()) == key
    return PERM[order[lo]].tolist()
covered = set(); overl = 0
for j in range(540):
    sp = spec(f"caseII_{j}"); std_groups(sp, 27, f"caseII_{j}"); C = back(sp, f"caseII_{j}", M27, "M27")
    req(tuple(C) in PS, f"caseII_{j}: pinned 6 is a partner")
    p = perm_to(C); g = inv(p)                      # p(M27) = C, so g(C) = M27
    assert apply(g, C) == M27
    D = apply(g, M27)
    cls = {tuple(apply(a, C)) for a in AUTM} | {tuple(apply(a, D)) for a in AUTM}
    req(cls <= PS, f"caseII_{j}: class inside partners")
    overl += bool(cls & covered); covered |= cls
log("case II: partners covered by the 540 classes:", len(covered), "of", len(PS), " classes overlapping an earlier one:", overl)
req(covered == PS, "case II coverage: every partner is equivalent to a pinned pair")
log("FAILURES:", len(FAIL), FAIL[:10])
print("RESULT", "ALL CHECKS PASS" if not FAIL else "FAILED")
sys.exit(1 if FAIL else 0)

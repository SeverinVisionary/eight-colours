"""Third emitter, written from the WORDS of PROOF.md sections 4, 8 and 9 (not from a specification's "groups").
Input per formula: only the packings (S, M27, S#, R# from the text; the pinned pair from own_lists.pickle, whose
origin own_lists.py has checked) and the number u from the table of section 8.  All lists are my own (own_lists.pickle).

PROOF.md does not say how variables are numbered or how the file is laid out.  These conventions (and nothing else)
are taken from audit/emit2.py:  c(q,i) = 1+8q+i with q the lexicographic index of the block;  m(T,i) = 1681+8t+i;
extra variables in the order miss, parity, cap;  r(i,j) = base+(i-1)b+(j-1);  literals of a clause sorted by variable,
clauses sorted as integer tuples;  in a packing formula x_B = position of B in the block range, the counter over all
blocks first.  A cube formula is G followed by the seven unit clauses in the order of the seven blocks.

usage: own_emit.py compare                 every needed formula: sha256 and size against audit/formulas.tsv.gz
       own_emit.py write <name> <file>     write one formula (name as in formulas.tsv.gz)"""
import sys, os, gzip, hashlib, itertools, pickle
HERE = os.path.dirname(os.path.abspath(__file__))
TSV = os.path.join(HERE, "..", "audit", "formulas.tsv.gz")
L = pickle.load(open(os.path.join(HERE, "own_lists.pickle"), "rb"))
V = list(itertools.combinations(range(10), 4)); T = list(itertools.combinations(range(10), 3))
ADJ = [[b for b in range(210) if len(set(V[a]) & set(V[b])) == 3] for a in range(210)]
STAR = [[q for q in range(210) if set(t) <= set(V[q])] for t in T]
members = lambda m: [q for q in range(210) if m >> q & 1]

class Counter:
    """Section 8, 'Counting conditions'.  x[1..n], r(i,j) for 1<=i<=n-1, 1<=j<=b."""
    def __init__(self, xs, b, first):
        self.x = [None] + list(xs); self.n = len(xs); self.b = b; self.first = first
        assert 0 < b < self.n
        self.used = (self.n - 1) * b
    def r(self, i, j): return self.first + (i - 1) * self.b + (j - 1)
    def at_most(self):
        x, r, n, b = self.x, self.r, self.n, self.b; out = []
        out.append([-x[1], r(1, 1)])                                   # not x1 or r(1,1)
        for j in range(2, b + 1): out.append([-r(1, j)])               # not r(1,j), j >= 2
        for i in range(2, n):
            out.append([-x[i], r(i, 1)]); out.append([-r(i - 1, 1), r(i, 1)])
            for j in range(2, b + 1):
                out.append([-x[i], -r(i - 1, j - 1), r(i, j)]); out.append([-r(i - 1, j), r(i, j)])
            out.append([-x[i], -r(i - 1, b)])
        out.append([-x[n], -r(n - 1, b)])                              # finally
        return out
    def exactly(self):
        x, r, n, b = self.x, self.r, self.n, self.b; out = self.at_most()
        out.append([-r(1, 1), x[1]])
        for i in range(2, n):
            out.append([-r(i, 1), r(i - 1, 1), x[i]])
            for j in range(2, b + 1):
                out.append([-r(i, j), r(i - 1, j), x[i]]); out.append([-r(i, j), r(i - 1, j), r(i - 1, j - 1)])
        out.append([r(n - 1, b), x[n]])
        if b >= 2: out.append([r(n - 1, b), r(n - 1, b - 1)])
        return out

def even(xs, first):
    """p_2..p_n extra, p_1 = x_1; p_j true exactly when one of p_{j-1}, x_j is true and the other false; not p_n."""
    out = []; prev = xs[0]
    for j in range(1, len(xs)):
        p = first + j - 1; x = xs[j]
        out += [[-p, prev, x], [-p, -prev, -x], [p, -prev, x], [p, prev, -x]]
        prev = p
    out.append([-prev])
    return out, len(xs) - 1

def lay(clauses, top, tail=()):
    cl = sorted(tuple(sorted(c, key=abs)) for c in clauses)
    assert all(len({abs(l) for l in c}) == len(c) for c in cl)
    nv = max(top, max(abs(l) for c in cl for l in c))
    return f"p cnf {nv} {len(cl) + len(tail)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in cl) + "".join(f"{u} 0\n" for u in tail)

def F(Am, Bm, u):
    """Section 8: the formula F(A, B, u); A gets colour 7, B colour 6; u None = no bound."""
    c = lambda q, i: 1 + 8 * q + i
    m = lambda t, i: 1681 + 8 * t + i
    nxt = 2641; cl = []
    for q in range(210): cl.append([c(q, i) for i in range(8)])                                   # alo
    for a in range(210):
        for b in ADJ[a]:
            if a < b: cl += [[-c(a, i), -c(b, i)] for i in range(8)]                              # edge
    for t in range(120):
        for i in range(8):                                                                        # mdef: m <-> no block of the star has colour i
            cl += [[-m(t, i), -c(q, i)] for q in STAR[t]]
            cl.append([m(t, i)] + [c(q, i) for q in STAR[t]])
    for t in range(120):                                                                          # miss: exactly one colour is missing
        xs = [m(t, i) for i in range(8)]; k = Counter(xs, 1, nxt); nxt += k.used
        cl.append(xs); cl += k.at_most()
    for x, y in itertools.combinations(range(10), 2):                                             # parity
        ts = [T.index(tuple(sorted((x, y, z)))) for z in range(10) if z not in (x, y)]
        for i in range(8):
            e, used = even([m(t, i) for t in ts], nxt); nxt += used; cl += e
    if u is not None:                                                                             # cap, colours 0..5
        for i in range(6):
            k = Counter([c(q, i) for q in range(210)], u, nxt); nxt += k.used; cl += k.at_most()
    Ab, Bb = members(Am), members(Bm); assert not Am & Bm
    cl += [[c(q, 7)] for q in Ab] + [[c(q, 6)] for q in Bb]                                       # pin
    s012 = STAR[T.index((0, 1, 2))]; free = [q for q in s012 if q not in Ab and q not in Bb]
    assert len(free) == 5 and free == sorted(free, key=lambda q: V[q])
    cl += [[c(q, i)] for i, q in enumerate(free)]                                                 # star: 0,1,2,3,4 in lexicographic order
    return cl, nxt - 1

def packing_formula(size, rng=None, maximal=False, inS=None, contains=None, excluded=None):
    """Section 4.  rng: the blocks that have a variable (None = all)."""
    rng = list(range(210)) if rng is None else rng
    x = {q: p + 1 for p, q in enumerate(rng)}; nxt = len(rng) + 1; cl = []
    for a in rng:
        for b in ADJ[a]:
            if a < b and b in x: cl.append([-x[a], -x[b]])                                        # P is a packing
    k = Counter([x[q] for q in rng], size, nxt); nxt += k.used; cl += k.exactly()                 # with exactly `size` blocks
    if maximal:                                                                                   # each block is in P or adjacent to a block of P
        for q in rng: cl.append([x[q]] + [x[b] for b in ADJ[q] if b in x])
    if contains is not None: cl.append([x[contains]])
    if inS is not None:                                                                           # exactly inS[1] of the blocks of inS[0] are in P
        k = Counter([x[q] for q in inS[0]], inS[1], nxt); nxt += k.used; cl += k.exactly()
    if excluded is not None:                                                                      # "some x_B with B in Q is false"
        for Q in excluded: cl.append([-x[q] for q in members(Q)])
    return cl, nxt - 1

GBODY = {}
def text_of(name):
    S, M27 = L["S"], L["M27"]; B0124 = V.index((0, 1, 2, 4))
    if name == "sqs_exhaustion": return lay(*packing_formula(30, excluded=L["sqs"]))
    if name in ("sqs_int1", "sqs_int3"): return lay(*packing_formula(30, inS=(members(S), int(name[-1]))))
    if name in ("A_A4_b28", "A_A4_b29"): return lay(*packing_formula(int(name[-2:]), maximal=True))
    if name == "A_A2": return lay(*packing_formula(27, maximal=True, contains=B0124, excluded=L["m27orbit"]))
    if name == "E26": return lay(*packing_formula(26, rng=[q for q in range(210) if not S >> q & 1], maximal=True, excluded=L["rm26"]))
    fam = name.split("_")[0]
    if fam in ("caseII", "s26", "s27", "s28"):
        A, B = L["pins"][name]; return lay(*F(A, B, {"caseII": 27, "s26": 26, "s27": 27, "s28": 28}[fam]))
    if fam == "cube":                                                   # G = F(R#, S#, no bound) and seven unit clauses
        if not GBODY: GBODY["t"] = lay(*F(L["RS"], L["SS"], None)); GBODY["n"] = int(GBODY["t"].split()[3])
        col = L["cubes"][int(name[5:])]; head, body = GBODY["t"].split("\n", 1)      # the header counts the seven unit clauses too
        return f"p cnf {head.split()[2]} {GBODY['n'] + 7}\n" + body + "".join(f"{1 + 8 * q + i} 0\n" for q, i in zip(L["seven"], col))
    raise ValueError(name)

def one(name):
    t = text_of(name); h = t[:t.index("\n")].split()
    return name, int(h[2]), int(h[3]), len(t), hashlib.sha256(t.encode()).hexdigest()

def compare():
    rows = [l.split("\t") for l in gzip.open(TSV, "rt").read().split("\n")[1:] if l]
    need = [r for r in rows if r[2] == "yes"]; print("rows", len(rows), "needed", len(need)); bad = 0; n = 0
    fams = {}
    # live cubes: the needed cube rows must be exactly the proper colourings of Lemma 12 (own brute force), each once
    proper = set(L["proper"]); live = [L["cubes"][int(r[0][5:])] for r in need if r[1] == "cubes_live"]
    okc = len(live) == 11520 == len(set(live)) and set(live) == proper
    print("ok  " if okc else "FAIL", "the 11,520 needed cube rows are exactly the 11,520 proper colourings of Lemma 12"); bad += not okc
    dead = [L["cubes"][int(r[0][5:])] for r in rows if r[1] == "cubes_dead"]
    okd = len(dead) == 10080 and not set(dead) & proper
    print("ok  " if okd else "FAIL", "no proper colouring is among the 10,080 rows marked not needed"); bad += not okd
    from multiprocessing import Pool
    with Pool(4) as p: res = p.map(one, [r[0] for r in need], chunksize=8)
    for r, got in zip(need, res):
        h = got; ok = got[1:] == (int(r[3]), int(r[4]), int(r[5]), r[6])
        f = fams.setdefault(r[1], [0, 0]); f[0] += 1; f[1] += ok; bad += not ok; n += 1
        if not ok: print("FAIL", r[0], h, r[3:7])
    for f, (a, b) in fams.items(): print(f"{f:16s} {b:6d} of {a:6d} byte-identical (sha256, bytes, variables, clauses)")
    print("RESULT", f"{n - (bad - (not okc) - (not okd))} of {n} needed formulas agree" + ("" if not bad else f"; FAILED {bad}")); sys.exit(1 if bad else 0)

if __name__ == "__main__":
    if sys.argv[1] == "compare": compare()
    else:
        t = text_of(sys.argv[2]); open(sys.argv[3], "w").write(t); print(sys.argv[2], hashlib.sha256(t.encode()).hexdigest())

"""Second emitter, written from a description of the encoding, without a look at the first emitter.
Each clause family is produced as a set of frozen literal tuples by its own small function, so the
semantics of each family can be tested in isolation (see check_fairness.py)."""
import hashlib, itertools, json, os, gzip

def lex_subsets(n, r):
    return list(itertools.combinations(range(n), r))

class Fresh:
    def __init__(self, used): self.next = used + 1
    def block(self, m):
        b = self.next; self.next += m; return b

def at_most(xs, b, fresh):
    """Sinz sequential counter. reg(i,j) for i=1..n-1, j=1..b means 'at least j of xs[0..i-1]' (one direction)."""
    n = len(xs)
    if b >= n: return []
    if b == 0: return [(-x,) for x in xs]
    base = fresh.block((n - 1) * b)
    reg = lambda i, j: base + (i - 1) * b + (j - 1)
    cl = [(-xs[0], reg(1, 1))] + [(-reg(1, j),) for j in range(2, b + 1)]
    for i in range(2, n):
        x = xs[i - 1]
        cl.append((-x, reg(i, 1))); cl.append((-reg(i - 1, 1), reg(i, 1)))
        for j in range(2, b + 1):
            cl.append((-x, -reg(i - 1, j - 1), reg(i, j))); cl.append((-reg(i - 1, j), reg(i, j)))
        cl.append((-x, -reg(i - 1, b)))
    cl.append((-xs[n - 1], -reg(n - 1, b)))
    return cl

def exactly(xs, b, fresh):
    n = len(xs)
    if b == 0: return [(-x,) for x in xs]
    if b == n: return [(x,) for x in xs]
    assert 0 < b < n
    base = fresh.block((n - 1) * b)
    reg = lambda i, j: base + (i - 1) * b + (j - 1)
    cl = [(-xs[0], reg(1, 1)), (-reg(1, 1), xs[0])] + [(-reg(1, j),) for j in range(2, b + 1)]
    for i in range(2, n):
        x = xs[i - 1]
        cl += [(-x, reg(i, 1)), (-reg(i - 1, 1), reg(i, 1)), (-reg(i, 1), reg(i - 1, 1), x)]
        for j in range(2, b + 1):
            cl += [(-x, -reg(i - 1, j - 1), reg(i, j)), (-reg(i - 1, j), reg(i, j)),
                   (-reg(i, j), reg(i - 1, j), x), (-reg(i, j), reg(i - 1, j), reg(i - 1, j - 1))]
        cl.append((-x, -reg(i - 1, b)))
    cl.append((-xs[n - 1], -reg(n - 1, b)))
    cl.append((reg(n - 1, b), xs[n - 1]))
    if b >= 2: cl.append((reg(n - 1, b), reg(n - 1, b - 1)))
    return cl

def exactly_one(xs, fresh):
    return [tuple(xs)] + at_most(xs, 1, fresh)

def even(xs, fresh):
    if len(xs) == 1: return [(-xs[0],)]
    base = fresh.block(len(xs) - 1)
    cl, prev = [], xs[0]
    for j in range(1, len(xs)):
        p, x = base + j - 1, xs[j]
        cl += [(-p, prev, x), (-p, -prev, -x), (p, -prev, x), (p, prev, -x)]
        prev = p
    cl.append((-prev,))
    return cl

def colouring(spec):
    n, w, k = spec["n"], spec["w"], spec["k"]
    assert w == 4
    V, T = lex_subsets(n, 4), lex_subsets(n, 3)
    vi = {v: i for i, v in enumerate(V)}
    ti = {t: i for i, t in enumerate(T)}
    c = lambda q, i: 1 + k * q + i
    m = lambda t, i: 1 + k * len(V) + k * t + i
    fresh = Fresh(k * (len(V) + len(T)))
    star = {t: [vi[v] for v in V if set(t) <= set(v)] for t in T}
    cl = []
    for g in spec["groups"]:
        ty = g["type"]
        if ty == "alo":
            cl += [tuple(c(q, i) for i in range(k)) for q in range(len(V))]
        elif ty == "edge":
            for a in range(len(V)):
                for b in range(a + 1, len(V)):
                    if len(set(V[a]) & set(V[b])) == 3:
                        cl += [(-c(a, i), -c(b, i)) for i in range(k)]
        elif ty == "mdef":
            for t in T:
                for i in range(k):
                    cl += [(-m(ti[t], i), -c(q, i)) for q in star[t]]
                    cl.append((m(ti[t], i),) + tuple(c(q, i) for q in star[t]))
        elif ty == "miss":
            for t in T:
                xs = [m(ti[t], i) for i in range(k)]
                cl += exactly_one(xs, fresh) if g["exactly"] == 1 else exactly(xs, g["exactly"], fresh)
        elif ty == "parity":
            assert g["want"] == 0
            for x, y in itertools.combinations(range(n), 2):
                thr = [ti[tuple(sorted((x, y, z)))] for z in range(n) if z != x and z != y]
                for i in range(k):
                    cl += even([m(t, i) for t in thr], fresh)
        elif ty == "cap":
            for i in g["colours"]:
                cl += at_most([c(q, i) for q in range(len(V))], g["bound"], fresh)
        elif ty in ("pin", "star", "cube"):
            cl += [(c(q, i),) for q, i in g["units"]]
        else:
            raise ValueError(ty)
    return cl, fresh.next - 1

def packing(spec, load):
    n = spec["n"]; V = lex_subsets(n, 4); vi = {v: i for i, v in enumerate(V)}
    blocks = list(range(len(V))) if spec["blocks"] == "all" else list(spec["blocks"])
    assert blocks == sorted(set(blocks))
    x = {q: p + 1 for p, q in enumerate(blocks)}
    fresh = Fresh(len(blocks))
    adj = {q: [r for r in blocks if r != q and len(set(V[q]) & set(V[r])) == 3] for q in blocks}
    cl = []
    for g in spec["groups"]:
        ty = g["type"]
        if ty == "packing":
            cl += [(-x[q], -x[r]) for q in blocks for r in adj[q] if r > q]
        elif ty == "exactly":
            cl += exactly([x[q] for q in blocks], g["bound"], fresh)
        elif ty == "maximality":
            cl += [(x[q],) + tuple(x[r] for r in adj[q]) for q in blocks]
        elif ty == "unit":
            cl += [(g["sign"] * x[vi[tuple(B)]],) for B in g["blocks"]]
        elif ty == "exactly_on":
            cl += exactly([x[vi[tuple(B)]] for B in g["blocks"]], g["bound"], fresh)
        elif ty == "blocking":
            sets = g["sets"] if "sets" in g else load(g)
            cl += [tuple(-x[q] for q in Q) for Q in sets]
        else:
            raise ValueError(ty)
    return cl, fresh.next - 1

def completeness(spec, load):
    base = spec["base"]; k = base["k"]; V = lex_subsets(base["n"], 4)
    c = lambda q, i: 1 + k * q + i
    bcl, top = colouring(base)
    pins = {q: i for g in base["groups"] if g["type"] == "pin" for q, i in g["units"]}
    sv = list(spec["split_verts"])
    cubes = spec["cubes"] if "cubes" in spec else load({"file": spec["cubes_file"], "sha256": spec["cubes_sha256"]})
    adjq = lambda a, b: len(set(V[a]) & set(V[b])) == 3
    cl = []
    for g in spec["groups"]:
        if g["type"] == "core":
            cl += [tuple(c(v, i) for i in range(k)) for v in sv]
            for u in sv:
                for v in sv + sorted(pins):
                    if u != v and adjq(u, v):
                        cl += [(-c(u, i), -c(v, i)) for i in range(k)]
            cl += [(c(v, pins[v]),) for v in sorted(pins) if any(adjq(v, u) for u in sv)]
        elif g["type"] == "block_cubes":
            cl += [tuple(-c(v, col) for v, col in zip(sv, cube)) for cube in cubes]
        else:
            raise ValueError(g["type"])
    return cl, top

def canon(cl):
    return sorted(tuple(sorted(c, key=lambda l: (abs(l), l))) for c in cl)

def text(cl, top):
    cl = canon(cl)
    nv = max(max((abs(l) for c in cl for l in c), default=0), top)
    return f"p cnf {nv} {len(cl)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in cl)

def loader(root):
    def load(g):
        p = os.path.join(root, g["file"])
        data = open(p, "rb").read() if os.path.exists(p) else gzip.open(p + ".gz", "rb").read()
        assert hashlib.sha256(data).hexdigest() == g["sha256"], "list hash differs from spec"
        return [[int(a) for a in ln.split()] for ln in data.decode().splitlines() if ln.strip()]
    return load

def formula(spec, load=None):
    kind = spec["kind"]
    if kind == "colouring": return colouring(spec)
    if kind == "packing": return packing(spec, load)
    if kind == "completeness": return completeness(spec, load)
    raise ValueError(kind)

def sha(s): return hashlib.sha256(s.encode()).hexdigest()

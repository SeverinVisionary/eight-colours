"""Write all 22,267 formulas with emit2.py and compare size and sha256 of each with formulas.tsv.gz.  Standard library only, about 3 minutes of processor time.
usage: compare_formulas.py [dir with spec/ and lists/]"""
import gzip, json, os, sys
from multiprocessing import Pool
import emit2
HERE = os.path.dirname(os.path.abspath(__file__))
A = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "archive")
FAIL = []
def req(c, m):
    if not c: FAIL.append(m); print("FAIL:", m)
CB = {}
def cube_base():
    sp = json.load(open(os.path.join(A, "spec", "F30_completeness.json"))); cl, top = emit2.colouring(sp["base"]); cl = emit2.canon(cl)
    CB.update(sv=sp["split_verts"], top=top, n=len(cl), body="".join(" ".join(map(str, c)) + " 0\n" for c in cl),
              cubes=[[int(x) for x in l.split()] for l in open(os.path.join(A, "lists", "cubes.txt")) if l.strip()])
def text(tag):
    if tag.startswith("cube_"):
        if not CB: cube_base()
        q = CB["cubes"][int(tag[5:])]
        return f"p cnf {CB['top']} {CB['n'] + 7}\n" + CB["body"] + "".join(f"{1 + 8 * v + c} 0\n" for v, c in zip(CB["sv"], q))
    sp = json.load(open(os.path.join(A, "spec", tag + ".json")))
    return emit2.text(*emit2.formula(sp, emit2.loader(os.path.join(A, "spec"))))
def one(tag):
    t = text(tag); h = t[:t.index("\n")].split(); return tag, int(h[2]), int(h[3]), len(t), emit2.sha(t)
def compare_with_table():
    rows = [l.split("\t") for l in gzip.open(os.path.join(HERE, "formulas.tsv.gz"), "rt").read().split("\n")[1:] if l]
    want = {r[0]: (int(r[3]), int(r[4]), int(r[5]), r[6]) for r in rows}; req(len(want) == len(rows) == 22267, "table has 22,267 ids")
    with Pool(4) as p: res = p.map(one, sorted(want), chunksize=16)
    for r in res: req(want[r[0]] == r[1:], r[0] + ": differs from the table")
    print(len(res), "formulas compared with formulas.tsv.gz"); print("RESULT", "ALL CHECKS PASS" if not FAIL else f"FAILED {len(FAIL)}"); sys.exit(1 if FAIL else 0)
if __name__ == "__main__": compare_with_table()

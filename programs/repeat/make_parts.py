"""Split the 12,184 needed names into fixed parts: part_main (the 8 single formulas) and part_0 .. part_7 (every family dealt out in turn)."""
import gzip, os
HERE = os.path.dirname(os.path.abspath(__file__))
TSV = os.path.join(HERE, "..", "audit", "formulas.tsv.gz")
rows = [l.split("\t") for l in gzip.open(TSV, "rt").read().split("\n")[1:] if l]; need = [r for r in rows if r[2] == "yes"]
fam = lambda f: [r[0] for r in need if r[1] == f]
long = ["s26", "s27", "caseII", "cubes_live"]; main = [r[0] for r in need if r[1] not in long]
parts = {"main": main, **{str(k): [] for k in range(8)}}; i = 0
for f in long:
    for n in fam(f): parts[str(i % 8)].append(n); i += 1
allnames = [n for p in parts.values() for n in p]
assert len(allnames) == 12184 == len(set(allnames)) and set(allnames) == {r[0] for r in need} and len(main) == 8
os.makedirs(os.path.join(HERE, "parts"), exist_ok=True)
for k, p in parts.items(): open(os.path.join(HERE, "parts", f"part_{k}.txt"), "w").write("\n".join(p) + "\n"); print(k, len(p))

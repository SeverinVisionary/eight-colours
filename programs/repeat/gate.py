"""Known-answer gate, run before any budget is spent.  Known values: the sha256 of the formulas (audit/formulas.tsv.gz) and the answers.
1 three needed formulas must be ACCEPTED;  2 the same route on a formula that must be satisfiable (sqs_exhaustion with one of the 2520
SQS taken out of the list) must say SATISFIABLE;  3 a proof with one changed byte must be refused;  4 a wrong record must be noticed."""
import os, sys
import run_full as R
from run_full import own_emit
os.makedirs(R.W, exist_ok=True); bad = 0
def row(name, text, **k):
    p = os.path.join(R.W, "gate.cnf"); open(p, "w").write(text); d = {"record_sha256": R.REC[name][6], "cnf_sha256": R.file_sha(p)}
    d.update(R.solve_and_check(p, **k)); d["cnf_sha256_after"] = R.file_sha(p); os.remove(p); return d
def want(what, got, exp, more=""):
    global bad
    ok = got == exp; bad += not ok; print("ok  " if ok else "FAIL", what, "->", got, more, flush=True)
for n in ("sqs_int1", "caseII_7", "cube_825"):
    d = row(n, own_emit.text_of(n)); want(n, R.verdict(d), "ACCEPTED", "proof sha256 " + d["proof_sha256"])
t = own_emit.lay(*own_emit.packing_formula(30, excluded=own_emit.L["sqs"][1:]))
d = row("sqs_exhaustion", t); want("changed formula is noticed", R.verdict(d), "NOT ACCEPTED: formula differs from the record")
d["record_sha256"] = d["cnf_sha256"]; want("satisfiable formula", R.verdict(d), "NOT ACCEPTED: SATISFIABLE")
class C:
    n = 0
    def __call__(s, b):
        s.n += 1
        if s.n != 3: return b
        i = b.index(b"\n") + 1                                         # the first literal of the first whole lemma line changes its sign
        while True:
            z = b.index(b"\n", i); f = b[i:z].split(b" ")
            if f[1] not in (b"d", b"0"): break
            i = z + 1
        f[1] = f[1][1:] if f[1][:1] == b"-" else b"-" + f[1]
        return b[:i] + b" ".join(f) + b[z:]
d = row("sqs_int1", own_emit.text_of("sqs_int1"), corrupt=C()); want("proof with one literal changed", R.verdict(d), "NOT ACCEPTED: proof refused", d["checker_last"])
print("GATE", "FAILED" if bad else "PASSED"); sys.exit(bool(bad))

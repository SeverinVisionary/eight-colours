"""Full repeat: solve the needed formulas again and check every proof with own_lrat.  Resumable; one JSON line per formula.

For each name: own_emit.py writes the formula; its sha256, taken from the file on disk before AND after the
run, must equal audit/formulas.tsv.gz; cadical writes a text LRAT proof into a pipe; this program reads the pipe, updates a
sha256 and hands the same bytes to own_lrat.  proof_sha256 is therefore the checksum of exactly the bytes that were checked.

A formula that is not ACCEPTED stops nothing: its line is written like any other, it is also appended to <out>.ALERT, and every
later call prints it again.  A formula interrupted from outside leaves no line and is run again by the next call.

usage: run_full.py <names file> <out.jsonl> <seconds> [workers]      environment: CADICAL, OWN_LRAT, WORK
Exit code: 0 = every name has a line and all are ACCEPTED, 1 = some formula was NOT ACCEPTED, 3 = names left (call again)."""
import sys, os, gzip, hashlib, json, subprocess, time, fcntl, resource
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import own_emit
CAD, CHK, W = os.environ["CADICAL"], os.environ["OWN_LRAT"], os.environ["WORK"]
REC = {r[0]: r for r in (l.split("\t") for l in gzip.open(own_emit.TSV, "rt").read().split("\n")[1:] if l)}

def file_sha(p):
    with open(p, "rb") as f: return hashlib.file_digest(f, "sha256").hexdigest()

def solve_and_check(cnf, corrupt=None):
    """cadical -> (sha256) -> own_lrat on the formula file cnf.  corrupt: a function on byte chunks, used only by the controls."""
    r, w = os.pipe()
    if hasattr(fcntl, 'F_SETPIPE_SZ'): fcntl.fcntl(w, fcntl.F_SETPIPE_SZ, 1 << 20)   # Linux only, for speed
    s = subprocess.Popen([CAD, "-q", "--lrat", "--no-binary", cnf, f"/dev/fd/{w}"], pass_fds=(w,), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.close(w)
    c = subprocess.Popen([CHK, cnf, "/dev/stdin"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, bufsize=0)
    h = hashlib.sha256(); n = 0; alive = True
    while True:
        b = os.read(r, 1 << 20)
        if not b: break
        if corrupt: b = corrupt(b)
        h.update(b); n += len(b)
        if alive:
            try:
                v = memoryview(b)
                while v: v = v[c.stdin.write(v):]
            except BrokenPipeError: alive = False          # the checker has refused; go on reading so that the solver ends normally
    os.close(r); sx = s.wait()
    try: c.stdin.close()
    except BrokenPipeError: pass
    out = c.stdout.read().decode(errors="replace").strip().split("\n"); cx = c.wait()
    return dict(solver_exit=sx, checker_exit=cx, checker_last=out[-1], checker_counts=out[0] if len(out) > 1 else "", proof_sha256=h.hexdigest(), proof_bytes=n)

def verdict(d):
    if d["cnf_sha256"] != d["cnf_sha256_after"] or d["cnf_sha256"] != d["record_sha256"]: return "NOT ACCEPTED: formula differs from the record"
    if d["solver_exit"] == 10: return "NOT ACCEPTED: SATISFIABLE"
    if d["solver_exit"] != 20: return "NOT ACCEPTED: solver ended without an answer"
    if d["checker_exit"] != 0 or d["checker_last"] != "s VERIFIED UNSAT": return "NOT ACCEPTED: proof refused"
    return "ACCEPTED"

def cpu():
    a, b = resource.getrusage(resource.RUSAGE_SELF), resource.getrusage(resource.RUSAGE_CHILDREN)
    return a.ru_utime + a.ru_stime + b.ru_utime + b.ru_stime

def one(a):
    name, out, t_end = a
    # s26 and s27 formulas run up to some minutes: they are not begun late in a slice
    if time.time() > t_end - (240 if REC[name][1] in ("s26", "s27") else 60): return None
    t0 = time.time(); c0 = cpu(); cnf = os.path.join(W, name + ".cnf")
    d = {"name": name, "family": REC[name][1]}
    try:
        with open(cnf, "w") as f: f.write(own_emit.text_of(name))
        d["record_sha256"] = REC[name][6]; d["cnf_sha256"] = file_sha(cnf); t1 = time.time()
        d.update(solve_and_check(cnf)); d["cnf_sha256_after"] = file_sha(cnf); d["verdict"] = verdict(d)
        d["emit_s"] = round(t1 - t0, 2); d["solve_and_check_s"] = round(time.time() - t1, 2)
    except Exception as e: d["verdict"] = f"NOT ACCEPTED: program error {type(e).__name__}: {e}"
    if os.path.exists(cnf): os.remove(cnf)
    d["cpu_s"] = round(cpu() - c0, 2)
    line = json.dumps(d) + "\n"
    with open(out, "a") as f: fcntl.flock(f, fcntl.LOCK_EX); f.write(line)
    if d["verdict"] != "ACCEPTED":
        with open(out + ".ALERT", "a") as f: f.write(line)
    return d

def main():
    names = open(sys.argv[1]).read().split(); out = sys.argv[2]; t_end = time.time() + float(sys.argv[3]); nw = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    assert len(set(names)) == len(names) and all(REC[n][2] == "yes" for n in names)
    os.makedirs(W, exist_ok=True); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    done = [json.loads(l)["name"] for l in open(out)] if os.path.exists(out) else []
    left = [n for n in names if n not in set(done)]; new = 0
    with Pool(nw) as p:
        for d in p.imap_unordered(one, [(n, out, t_end) for n in left], chunksize=1):
            if d:
                new += 1
                if d["verdict"] != "ACCEPTED": print("ALERT", d["name"], d["verdict"], flush=True)
    rows = [json.loads(l) for l in open(out)] if os.path.exists(out) else []
    bad = [r for r in rows if r["verdict"] != "ACCEPTED"]; miss = len(names) - len({r["name"] for r in rows})
    for r in bad: print("ALERT", r["name"], r["verdict"])
    print(f"PROGRESS new {new}, lines {len(rows)} of {len(names)}, ACCEPTED {len(rows) - len(bad)}, NOT ACCEPTED {len(bad)}, left {miss}, cpu hours so far {sum(r['cpu_s'] for r in rows) / 3600:.2f}")
    sys.exit(1 if bad else 3 if miss else 0)
if __name__ == "__main__": main()

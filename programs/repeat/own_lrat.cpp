// Checker for proofs in text LRAT (unit-propagation hints only; a line with a negative hint is refused).
// Shares no code with cake_lpr, drat-trim or lrat-check.
//   own_lrat <formula.cnf> <proof.lrat or fifo>
// Prints "s VERIFIED UNSAT" and exits 0 only if every proof line was checked and the empty clause was derived.
//
// Soundness argument.  Clause ids 1..m are the clauses of the formula in file order.  For a proof line "id L 0 H 0" set all
// literals of L false.  Go through the hints in order: the hinted clause must be present; if all its literals are false, the
// line is accepted (L follows from the present clauses); if all but one are false, that one is set true (its negation false);
// otherwise the proof is refused.  A line that ends without a falsified hint clause is refused.  Deleting never hurts.
// A token with more than 18 characters is refused, so no number can overflow.  (Added after the recorded run of all formulas,
// whose proofs were written by the solver.  The earlier version cut such tokens off.)
#include <climits>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
using namespace std;
static vector<int*> cl;            // cl[id] = {len, lits...} or null
static vector<unsigned> fal;       // fal[index(lit)] == stamp  <=>  lit is false now
static unsigned stamp = 0;
static inline size_t ix(int l) { return l > 0 ? 2 * (size_t)l : 2 * (size_t)(-l) + 1; }
static void die(const char* m, long long line) { printf("s NOT VERIFIED: %s (proof line %lld)\n", m, line); exit(1); }
static void put(long long id, const vector<int>& L) {
    if (id <= 0) die("bad id", id);
    if ((size_t)id >= cl.size()) cl.resize((size_t)id * 3 / 2 + 16, nullptr);
    if (cl[id]) die("id used twice", id);
    int* p = (int*)malloc(sizeof(int) * (L.size() + 1)); p[0] = (int)L.size();
    for (size_t i = 0; i < L.size(); i++) p[i + 1] = L[i];
    cl[id] = p;
}
int main(int argc, char** argv) {
    if (argc != 3) { fprintf(stderr, "usage\n"); return 2; }
    FILE* f = fopen(argv[1], "r"); if (!f) { perror("cnf"); return 2; }
    long long nv = 0, nc = 0; char buf[256];
    if (fscanf(f, " p cnf %lld %lld", &nv, &nc) != 2 || nv < 0 || nv > INT_MAX / 4) { fprintf(stderr, "header\n"); return 2; }
    vector<int> L; long long id = 0; int x;
    while (fscanf(f, "%d", &x) == 1) {
        if (x == 0) { put(++id, L); L.clear(); }
        else { if (x == INT_MIN || abs(x) > nv) { fprintf(stderr, "variable out of range\n"); return 2; } L.push_back(x); }
    }
    fclose(f);
    if (id != nc || !L.empty()) { fprintf(stderr, "clause count differs from header\n"); return 2; }
    fal.assign(2 * (size_t)nv + 2, 0);
    FILE* g = fopen(argv[2], "r"); if (!g) { perror("proof"); return 2; }
    static char io[1 << 22]; setvbuf(g, io, _IOFBF, sizeof io);
    long long line = 0, added = 0, deleted = 0, hints = 0; bool empty = false; vector<long long> H;
    // token reader
    auto tok = [&](char* b) -> int {            // 0 = end of file, 1 = token, 2 = token followed by end of line
        int c = getc_unlocked(g);
        while (c == ' ' || c == '\t' || c == '\r') c = getc_unlocked(g);
        if (c == EOF) return 0;
        if (c == '\n') { b[0] = 0; return 2; }
        int n = 0;
        while (c != EOF && c != ' ' && c != '\n' && c != '\t' && c != '\r') { if (n >= 18) die("token too long", line + 1); b[n++] = (char)c; c = getc_unlocked(g); }
        b[n] = 0;
        while (c == ' ' || c == '\t' || c == '\r') c = getc_unlocked(g);
        if (c == '\n' || c == EOF) return 2;
        ungetc(c, g); return 1;
    };
    for (;;) {
        int r = tok(buf); if (r == 0) break;
        if (buf[0] == 0) continue;               // empty line
        line++;
        if (r == 2) die("short line", line);
        char* e; long long lid = strtoll(buf, &e, 10); if (*e) die("id is not a number", line);
        r = tok(buf); if (r == 0) die("truncated", line);
        if (buf[0] == 'd' && buf[1] == 0) {
            while (r == 1) {
                r = tok(buf); long long d = strtoll(buf, &e, 10); if (*e) die("bad number", line);
                if (d == 0) { if (r != 2) die("text after 0", line); break; }
                if (d < 0 || (size_t)d >= cl.size() || !cl[d]) die("deletes a clause that is not present", line);
                free(cl[d]); cl[d] = nullptr; deleted++;
            }
            continue;
        }
        L.clear(); H.clear(); int zeros = 0;
        for (;;) {
            long long v = strtoll(buf, &e, 10); if (*e || buf[0] == 0) die("bad number", line);
            if (v == 0) { zeros++; if (zeros == 2) { if (r != 2) die("text after second 0", line); break; } }
            else if (zeros == 0) { if (v > nv || -v > nv) die("variable out of range", line); L.push_back((int)v); }
            else H.push_back(v);
            if (r == 2) die("line ends before second 0", line);
            r = tok(buf); if (r == 0) die("truncated", line);
        }
        if (++stamp == 0) die("stamp overflow", line);
        for (int l : L) fal[ix(l)] = stamp;
        bool conflict = false;
        for (long long h : H) {
            if (h <= 0) die("negative hint (RAT) is not supported", line);
            if ((size_t)h >= cl.size() || !cl[h]) die("hint names a clause that is not present", line);
            int* p = cl[h]; int free_lit = 0, nfree = 0;
            for (int i = 1; i <= p[0]; i++) if (fal[ix(p[i])] != stamp) { free_lit = p[i]; if (++nfree > 1) break; }
            hints++;
            if (nfree == 0) { conflict = true; break; }
            if (nfree > 1) die("hint clause is not unit", line);
            fal[ix(-free_lit)] = stamp;
        }
        if (!conflict) die("no conflict reached", line);
        put(lid, L); added++;
        if (L.empty()) empty = true;
    }
    printf("c formula clauses %lld, proof lines added %lld, deleted %lld, hints used %lld\n", nc, added, deleted, hints);
    if (!empty) { printf("s NOT VERIFIED: empty clause not derived\n"); return 1; }
    printf("s VERIFIED UNSAT\n"); return 0;
}

// Independent checker: k stacks in series, sorter with lookahead L vs adaptive adversary.
// Written from SPEC.md only.
//
// Usage:
//   game W k L n            decide W(k,L,n)            (unrestricted game)
//   game R k L file         decide restricted game on family F read from file
//   game count k n          number of trains of length n sortable offline by k stacks
//   game c k L nmax         for n=1..nmax: restricted game on F = {offline k-sortable trains of length n}
//   game sortable k file    for each train in file say whether it is offline sortable by k stacks
// Options (after the positional arguments), each "name=value":
//   greedy=0|1   shortcut G: if the top of Sk is the next number needed, play "out" and consider nothing else
//   dead=0|1     shortcut D: a move that puts a larger item on top of a smaller item in Sk is treated as losing
//   relabel=0|1  shortcut R: (unrestricted game only) subtract the number m of items already output from
//                every label, and key the table by (n-m, ...); the table is then shared between different n
//   closed=0|1   shortcut C: a position is lost if its stacks + visible window alone (unseen items deleted)
//                cannot be sorted
//   adv=0|1      order in which the adversary's choices are tried (0 ascending, 1 descending). No effect on result.
//   order=0|1|2  order in which sorter moves are tried. No effect on result.
//   maxlog2=N    cap on hash table size (2^N slots of 16 bytes)
// Defaults: greedy=1 dead=1 relabel=1 closed=1 adv=0 order=0 maxlog2=27
//
// The only other device is memoisation: the value (sorter wins / sorter loses) of every position is
// stored under a key that determines the whole position, and short-circuit evaluation of
// "exists a sorter move such that for all adversary replies".

#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <vector>
#include <array>
#include <string>
#include <algorithm>
#include <chrono>
#include <fstream>
#include <sstream>
#include <iostream>

typedef unsigned __int128 u128;
static const int MAXN = 15;   // items are 1..15 (one nibble each, 0 is the separator)
static const int MAXK = 4;

// ---------------- options ----------------
static int optGreedy = 1, optDead = 1, optRelabel = 1, optClosed = 1, optAdv = 0, optOrder = 0, optMaxLog2 = 27, optEtc = 1, optClosed1 = 0;
static const char* optOrdEmpty = "ut";   // used when S1 is empty
static const char* optOrdFull = "ut";    // used when S1 is not empty

// ---------------- position ----------------
static int n, k, L;
static int st[MAXK][MAXN + 1], sz[MAXK];   // stacks, st[i][sz[i]-1] is the top
static int m;                              // number of items already output (they are 1..m)
static int pre[MAXN + 1];                  // revealed items in order of revelation
static int r;                              // number of revealed items
static int t;                              // number of taken items (pre[0..t) are taken, pre[t..r) is the visible window)
static uint32_t unseen;                    // bit x set <=> item x not yet revealed
static int qlen;                           // total number of items that pass through the queue (= n in the real game)
static bool closedMode = false;            // true while evaluating a "closed" sub-position (shortcut C)
// restricted game
static bool restricted = false;
static std::vector<std::array<int, MAXN + 1>> trie;  // trie[node][x] = child reached by revealing x, or 0
static int node;                           // current trie node (root = 0... we use index 1 as root so 0 = none)

// ---------------- hash table ----------------
// slot = (key << 1) | value ; key is never 0 (it has a leading marker nibble), so slot 0 = empty.
static std::vector<u128> table;
static uint64_t tmask = 0, tcount = 0;
static int tlog2 = 0;

static inline uint64_t mix(u128 x) {
    uint64_t a = (uint64_t)x, b = (uint64_t)(x >> 64);
    a ^= b * 0x9E3779B97F4A7C15ULL;
    a ^= a >> 30; a *= 0xBF58476D1CE4E5B9ULL;
    a ^= a >> 27; a *= 0x94D049BB133111EBULL;
    a ^= a >> 31;
    return a;
}
static void tableInit(int lg) {
    tlog2 = lg;
    table.assign((size_t)1 << lg, (u128)0);
    tmask = ((uint64_t)1 << lg) - 1;
    tcount = 0;
}
static void tableGrow() {
    if (tlog2 >= optMaxLog2) {
        fprintf(stderr, "FATAL: hash table full (2^%d slots, %llu entries). Result NOT computed.\n", tlog2,
                (unsigned long long)tcount);
        printf("ABORTED: out of memory budget\n");
        exit(3);
    }
    std::vector<u128> old;
    old.swap(table);
    tlog2++;
    table.assign((size_t)1 << tlog2, (u128)0);
    tmask = ((uint64_t)1 << tlog2) - 1;
    for (u128 e : old)
        if (e) {
            uint64_t h = mix(e >> 1) & tmask;
            while (table[h]) h = (h + 1) & tmask;
            table[h] = e;
        }
}
static inline int tableGet(u128 key) {
    uint64_t h = mix(key) & tmask;
    while (true) {
        u128 e = table[h];
        if (!e) return -1;
        if ((e >> 1) == key) return (int)(e & 1);
        h = (h + 1) & tmask;
    }
}
static inline void tablePut(u128 key, int v) {
    if ((tcount + 1) * 10 > ((uint64_t)1 << tlog2) * 7) tableGrow();
    uint64_t h = mix(key) & tmask;
    while (table[h]) h = (h + 1) & tmask;
    table[h] = (key << 1) | (u128)(v & 1);
    tcount++;
}

// ---------------- key ----------------
// Sequence of nibbles: marker 1, header, S1 items, 0, S2 items, 0, ..., Sk items, 0, then either the
// window items (unrestricted) or a 32-bit trie node id (restricted).
//   header = m (no relabel) or n-m (relabel; then every item has m subtracted).
// The marker makes the length of the nibble sequence recoverable, exactly k zeros follow the header
// before the tail, so distinct positions get distinct keys.
// Unrestricted: (m, stacks, window) determine the unseen set (everything else above m) and t, r.
// Restricted: the trie node determines the whole revealed prefix, and t = m + total stack size.
static inline u128 makeKey() {
    u128 x = closedMode ? 2 : 1;   // closed sub-positions live in their own key space
    int off = 0;
    if (!restricted && optRelabel) { off = m; x = (x << 4) | (u128)(n - m); }
    else x = (x << 4) | (u128)m;
    for (int i = 0; i < k; i++) {
        for (int j = 0; j < sz[i]; j++) x = (x << 4) | (u128)(st[i][j] - off);
        x <<= 4;
    }
    if (restricted) x = (x << 32) | (u128)(uint32_t)node;
    else
        for (int j = t; j < r; j++) x = (x << 4) | (u128)(pre[j] - off);
    return x;
}

// ---------------- search ----------------
static uint64_t nodesVisited = 0, statWin = 0, statLossClosed = 0, statLossClosed1 = 0, statLossSearch = 0, statClosedStates = 0;
static bool solve();
static int peek();

// The sorter has committed to "take"; the item pre[t] (already revealed) goes on S1.
static bool doTake(bool) {
    int x = pre[t];
    if (optDead && k == 1 && sz[0] > 0 && x > st[0][sz[0] - 1]) return false;  // shortcut D (Sk = S1)
    st[0][sz[0]++] = x; t++;
    bool w = solve();
    t--; sz[0]--;
    return w;
}
// same move, but only peek at the resulting position
static int doTakePeek() {
    int x = pre[t];
    if (optDead && k == 1 && sz[0] > 0 && x > st[0][sz[0] - 1]) return 0;
    st[0][sz[0]++] = x; t++;
    int v = peek();
    t--; sz[0]--;
    return v;
}

// value of the sorter move "take" (true = sorter still wins whatever the adversary reveals)
static bool takeMove() {
    int target = std::min(n, t + 1 + L);   // number of items that must be revealed once the take is done
    if (r >= target) return doTake(false);
    // adversary reveals exactly one more item (with L = 0 this is the item being taken)
    // pass 0 (optEtc): only look the resulting positions up; if one is already known lost, stop.
    // pass 1: search the ones not already known to be won.
    uint32_t knownWin = 0;
    for (int pass = optEtc ? 0 : 1; pass < 2; pass++) {
        for (int idx = 1; idx <= n; idx++) {
            int x = optAdv ? (n + 1 - idx) : idx;
            if (knownWin >> x & 1) continue;
            int c = 0, save = node;
            if (restricted) { c = trie[node][x]; if (!c) continue; node = c; }
            else if (!(unseen >> x & 1)) continue;
            pre[r++] = x; unseen &= ~(1u << x);
            int v;
            if (pass == 0) v = doTakePeek(); else v = doTake(false) ? 1 : 0;
            unseen |= (1u << x); r--; node = save;
            if (v == 0) return false;
            if (v == 1) knownWin |= 1u << x;
        }
    }
    return true;
}

static bool tryShift(int i) {
    // shift from stack index i to i+1 (0-based); returns value of resulting position
    int x = st[i][sz[i] - 1];
    if (optDead && i + 1 == k - 1 && sz[k - 1] > 0 && x > st[k - 1][sz[k - 1] - 1]) return false;  // shortcut D
    sz[i]--; st[i + 1][sz[i + 1]++] = x;
    bool w = solve();
    sz[i + 1]--; st[i][sz[i]++] = x;
    return w;
}

// Shortcut C.  Forget every unseen item: keep only the stacks and the visible window (as the whole
// remaining queue), renumbered 1..j in the same relative order, with nothing output yet.  If that
// fully-known position cannot be sorted, the real position is lost.  Returns true if it is lost.
static bool closedLost() {
    int rank[MAXN + 2]; bool present[MAXN + 2];
    for (int x = 0; x <= MAXN + 1; x++) present[x] = false;
    for (int i = 0; i < k; i++) for (int j = 0; j < sz[i]; j++) present[st[i][j]] = true;
    for (int j = t; j < r; j++) present[pre[j]] = true;
    int cnt = 0;
    for (int x = 1; x <= MAXN; x++) if (present[x]) rank[x] = ++cnt;
    // key of the closed position, built directly (must equal makeKey() of the closed position below)
    u128 ck = 2;
    ck = (ck << 4) | (u128)(optRelabel ? cnt : 0);
    for (int i = 0; i < k; i++) {
        for (int j = 0; j < sz[i]; j++) ck = (ck << 4) | (u128)rank[st[i][j]];
        ck <<= 4;
    }
    for (int j = t; j < r; j++) ck = (ck << 4) | (u128)rank[pre[j]];
    int v = tableGet(ck);
    if (v >= 0) return v == 0;
    // not known yet: set the closed position up and solve it
    int sn = n, sm = m, st_ = t, sr = r, sL = L, sq = qlen, snode = node;
    uint32_t su = unseen; bool srest = restricted;
    int sst[MAXK][MAXN + 1], spre[MAXN + 1];
    memcpy(sst, st, sizeof(st)); memcpy(spre, pre, sizeof(pre));
    for (int i = 0; i < k; i++) for (int j = 0; j < sz[i]; j++) st[i][j] = rank[sst[i][j]];
    int w = 0;
    for (int j = st_; j < sr; j++) pre[w++] = rank[spre[j]];
    n = cnt; m = 0; t = 0; r = w; qlen = w; L = 0; unseen = 0; restricted = false; closedMode = true;
    if (makeKey() != ck) { fprintf(stderr, "INTERNAL ERROR: closed key mismatch\n"); exit(4); }
    bool win = solve();
    closedMode = false;
    n = sn; m = sm; t = st_; r = sr; L = sL; qlen = sq; node = snode; unseen = su; restricted = srest;
    memcpy(st, sst, sizeof(st)); memcpy(spre, pre, sizeof(pre));
    return !win;
}

// Shortcut C1.  Same idea as C, but keep ONE unseen item x and put it at the end of the queue (after
// the visible window).  If for some unseen x that fully-known position cannot be sorted, the real
// position is lost: in the real game x does arrive after the window, and deleting the other unseen
// items from a successful run would give a successful run of this small position.
static bool closed1Lost() {
    bool lost = false;
    for (int x = 1; x <= n && !lost; x++) if (unseen >> x & 1) {
        pre[r++] = x;
        lost = closedLost();
        r--;
    }
    return lost;
}

// Cheap look at the current position: 1 = known win, 0 = known loss, -1 = not known yet.
// Never searches the real game (it may solve a closed sub-position, shortcut C).
static int peek() {
    if (m == n) return 1;
    int v = tableGet(makeKey());
    if (v >= 0) return v;
    if (optClosed && !closedMode && unseen != 0 && closedLost()) return 0;
    return -1;
}

static int peekShift(int i) {
    int x = st[i][sz[i] - 1];
    if (optDead && i + 1 == k - 1 && sz[k - 1] > 0 && x > st[k - 1][sz[k - 1] - 1]) return 0;
    sz[i]--; st[i + 1][sz[i + 1]++] = x;
    int v = peek();
    sz[i + 1]--; st[i][sz[i]++] = x;
    return v;
}

// true <=> the sorter, to move, wins from the current position
static bool solve() {
    if (m == n) return true;   // everything is on the output, in order
    u128 key = makeKey();
    int v = tableGet(key);
    if (v >= 0) return v != 0;
    nodesVisited++;
    if (optClosed && !closedMode && unseen != 0 && closedLost()) { statLossClosed++; return false; }   // not stored: cheap to redo
    if (optClosed1 && !closedMode && unseen != 0 && closed1Lost()) { statLossClosed1++; tablePut(key, 0); return false; }
    bool res = false;
    // out: only legal-and-not-losing when the top of Sk is the next number needed
    if (sz[k - 1] > 0 && st[k - 1][sz[k - 1] - 1] == m + 1) {
        sz[k - 1]--; m++;
        res = solve();
        m--; sz[k - 1]++;
        if (optGreedy) {   // shortcut G
            if (closedMode) statClosedStates++; else if (res) statWin++; else statLossSearch++;
            tablePut(key, res); return res;
        }
    }
    // first only look up the positions after each shift: if one is already known won, we are done;
    // those already known lost are not searched again.
    uint32_t shiftLost = 0;
    if (optEtc)
        for (int i = 0; i <= k - 2 && !res; i++) if (sz[i] > 0) {
            int pv = peekShift(i);
            if (pv == 1) res = true; else if (pv == 0) shiftLost |= 1u << i;
        }
    {
        // order in which the sorter's moves are tried; affects speed only
        const char* ord = sz[0] == 0 ? optOrdEmpty : optOrdFull;
        for (const char* p = ord; *p && !res; p++) {
            if (*p == 't') { if (t < qlen) res = takeMove(); }
            else if (*p == 'u') { for (int i = 0; i <= k - 2 && !res; i++) if (sz[i] > 0 && !(shiftLost >> i & 1)) res = tryShift(i); }   // shifts, S1 first
            else if (*p == 'd') { for (int i = k - 2; i >= 0 && !res; i--) if (sz[i] > 0 && !(shiftLost >> i & 1)) res = tryShift(i); }   // shifts, S(k-1) first
            else if (*p == 'a') { if (sz[0] > 0 && !(shiftLost & 1)) res = tryShift(0); }                                            // shift 1 only
            else if (*p == 'b') { for (int i = 1; i <= k - 2 && !res; i++) if (sz[i] > 0 && !(shiftLost >> i & 1)) res = tryShift(i); }   // shifts 2..k-1
        }
    }
    if (closedMode) statClosedStates++; else if (res) statWin++; else statLossSearch++;
    tablePut(key, res);
    return res;
}

// Before the first sorter move the adversary reveals the first min(L, n) items, one by one.
static bool initialReveal() {
    if (r >= std::min(L, n)) return solve();
    for (int idx = 1; idx <= n; idx++) {
        int x = optAdv ? (n + 1 - idx) : idx;
        if (restricted) {
            int c = trie[node][x];
            if (!c) continue;
            int save = node;
            node = c; pre[r++] = x; unseen &= ~(1u << x);
            bool w = initialReveal();
            unseen |= (1u << x); r--; node = save;
            if (!w) return false;
        } else {
            if (!(unseen >> x & 1)) continue;
            pre[r++] = x; unseen &= ~(1u << x);
            bool w = initialReveal();
            unseen |= (1u << x); r--;
            if (!w) return false;
        }
    }
    return true;
}

static void resetPosition() {
    for (int i = 0; i < MAXK; i++) sz[i] = 0;
    m = 0; r = 0; t = 0; qlen = n; closedMode = false;
    unseen = 0;
    for (int x = 1; x <= n; x++) unseen |= 1u << x;
    node = 1;
}

static double now() {
    return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();
}

// ---------------- unrestricted ----------------
static bool W(int kk, int LL, int nn) {
    k = kk; L = LL; n = nn; restricted = false;
    resetPosition();
    return initialReveal();
}

// ---------------- restricted ----------------
static void buildTrie(const std::vector<std::vector<int>>& F) {
    trie.clear();
    std::array<int, MAXN + 1> z; z.fill(0);
    trie.push_back(z);  // index 0 unused (= "no child")
    trie.push_back(z);  // index 1 = root
    for (auto& p : F) {
        int cur = 1;
        for (int x : p) {
            if (!trie[cur][x]) { trie.push_back(z); trie[cur][x] = (int)trie.size() - 1; }
            cur = trie[cur][x];
        }
    }
}
static bool Rgame(int kk, int LL, const std::vector<std::vector<int>>& F) {
    k = kk; L = LL; n = (int)F[0].size(); restricted = true;
    buildTrie(F);
    resetPosition();
    tableInit(16);
    return initialReveal();
}

// ---------------- offline sortability ----------------
// A single fixed train, everything revealed from the start: the adversary never has a choice.
// Uses the unrestricted machinery with r = n (key = (m, stacks, rest of queue)); the table may be
// shared between trains because the key contains the whole remaining queue.
static bool sortableOffline(int kk, const std::vector<int>& p) {
    k = kk; n = (int)p.size(); L = n; restricted = false;
    resetPosition();
    for (int i = 0; i < n; i++) pre[i] = p[i];
    r = n; unseen = 0;
    return solve();
}

static std::vector<std::vector<int>> sortableList(int kk, int nn) {
    std::vector<std::vector<int>> F;
    std::vector<int> p(nn);
    for (int i = 0; i < nn; i++) p[i] = i + 1;
    tableInit(16);
    do {
        if (sortableOffline(kk, p)) F.push_back(p);
    } while (std::next_permutation(p.begin(), p.end()));
    return F;
}

static std::vector<std::vector<int>> readFamily(const char* fn) {
    std::vector<std::vector<int>> F;
    std::ifstream in(fn);
    if (!in) { fprintf(stderr, "cannot open %s\n", fn); exit(2); }
    std::string line;
    while (std::getline(in, line)) {
        std::istringstream ss(line);
        std::vector<int> p; int x;
        while (ss >> x) p.push_back(x);
        if (p.empty()) continue;
        F.push_back(p);
    }
    if (F.empty()) { fprintf(stderr, "empty family\n"); exit(2); }
    size_t len = F[0].size();
    if (len > (size_t)MAXN) { fprintf(stderr, "train too long\n"); exit(2); }
    for (auto& p : F) {
        if (p.size() != len) { fprintf(stderr, "trains of different lengths\n"); exit(2); }
        std::vector<int> q = p; std::sort(q.begin(), q.end());
        for (size_t i = 0; i < len; i++) if (q[i] != (int)i + 1) { fprintf(stderr, "not a permutation\n"); exit(2); }
    }
    return F;
}

int main(int argc, char** argv) {
    if (argc < 2) { fprintf(stderr, "see source for usage\n"); return 2; }
    std::string cmd = argv[1];
    std::vector<std::string> pos;
    for (int i = 2; i < argc; i++) {
        std::string a = argv[i];
        size_t e = a.find('=');
        if (e == std::string::npos) { pos.push_back(a); continue; }
        std::string nm = a.substr(0, e); int val = atoi(a.substr(e + 1).c_str());
        if (nm == "orde") { optOrdEmpty = strdup(a.substr(e + 1).c_str()); continue; }
        if (nm == "ordf") { optOrdFull = strdup(a.substr(e + 1).c_str()); continue; }
        if (nm == "greedy") optGreedy = val;
        else if (nm == "dead") optDead = val;
        else if (nm == "relabel") optRelabel = val;
        else if (nm == "closed") optClosed = val;
        else if (nm == "etc") optEtc = val;
        else if (nm == "closed1") optClosed1 = val;
        else if (nm == "adv") optAdv = val;
        else if (nm == "order") optOrder = val;
        else if (nm == "maxlog2") optMaxLog2 = val;
        else { fprintf(stderr, "unknown option %s\n", nm.c_str()); return 2; }
    }
    double t0 = now();
    struct StatPrinter { ~StatPrinter() { if (getenv("GAME_STATS")) fprintf(stderr, "stats: win=%llu lossSearch=%llu lossClosed=%llu lossClosed1=%llu closedSub=%llu\n",
        (unsigned long long)statWin, (unsigned long long)statLossSearch, (unsigned long long)statLossClosed, (unsigned long long)statLossClosed1, (unsigned long long)statClosedStates); } } statPrinter;
    if (cmd == "W" && pos.size() == 3) {
        int kk = atoi(pos[0].c_str()), LL = atoi(pos[1].c_str()), nn = atoi(pos[2].c_str());
        if (kk < 1 || kk > MAXK || nn < 1 || nn > MAXN || LL < 0) { fprintf(stderr, "bad args\n"); return 2; }
        tableInit(16);
        bool w = W(kk, LL, nn);
        printf("W(%d,%d,%d) = %s   states=%llu  time=%.2fs\n", kk, LL, nn, w ? "TRUE" : "FALSE",
               (unsigned long long)tcount, now() - t0);
    } else if (cmd == "Wseq" && pos.size() == 3) {
        // W(k,L,n) for n = 1..nmax in one process, keeping the table (useful with relabel=1 only)
        int kk = atoi(pos[0].c_str()), LL = atoi(pos[1].c_str()), nmax = atoi(pos[2].c_str());
        if (kk < 1 || kk > MAXK || nmax < 1 || nmax > MAXN || LL < 0) { fprintf(stderr, "bad args\n"); return 2; }
        tableInit(16);
        for (int nn = 1; nn <= nmax; nn++) {
            double t1 = now();
            if (!optRelabel) tableInit(16);
            bool w = W(kk, LL, nn);
            printf("W(%d,%d,%d) = %s   states(cumulative)=%llu  time=%.2fs\n", kk, LL, nn, w ? "TRUE" : "FALSE",
                   (unsigned long long)tcount, now() - t1);
            fflush(stdout);
        }
    } else if (cmd == "R" && pos.size() == 3) {
        int kk = atoi(pos[0].c_str()), LL = atoi(pos[1].c_str());
        auto F = readFamily(pos[2].c_str());
        bool w = Rgame(kk, LL, F);
        printf("R(k=%d,L=%d,%s; |F|=%zu, n=%d) = %s   states=%llu  time=%.2fs\n", kk, LL, pos[2].c_str(), F.size(),
               n, w ? "SOME SORTER SORTS ALL OF F" : "NO SORTER SORTS ALL OF F", (unsigned long long)tcount,
               now() - t0);
    } else if (cmd == "count" && pos.size() == 2) {
        int kk = atoi(pos[0].c_str()), nn = atoi(pos[1].c_str());
        auto F = sortableList(kk, nn);
        printf("sortable(k=%d,n=%d) = %zu   states=%llu  time=%.2fs\n", kk, nn, F.size(),
               (unsigned long long)tcount, now() - t0);
    } else if (cmd == "c" && pos.size() == 3) {
        int kk = atoi(pos[0].c_str()), LL = atoi(pos[1].c_str()), nmax = atoi(pos[2].c_str());
        for (int nn = 1; nn <= nmax; nn++) {
            double t1 = now();
            auto F = sortableList(kk, nn);
            bool w = Rgame(kk, LL, F);
            printf("k=%d L=%d n=%d |F|=%zu : %s   states=%llu  time=%.2fs\n", kk, LL, nn, F.size(),
                   w ? "some sorter sorts all of F" : "NO sorter sorts all of F", (unsigned long long)tcount,
                   now() - t1);
            fflush(stdout);
            if (!w) { printf("c(%d,%d) = %d\n", kk, LL, nn); break; }
        }
    } else if (cmd == "sortable" && pos.size() == 2) {
        int kk = atoi(pos[0].c_str());
        auto F = readFamily(pos[1].c_str());
        tableInit(16);
        size_t cnt = 0;
        for (auto& p : F) if (sortableOffline(kk, p)) cnt++;
        printf("%zu of %zu trains in %s are offline sortable by %d stacks\n", cnt, F.size(), pos[1].c_str(), kk);
    } else {
        fprintf(stderr, "bad command\n");
        return 2;
    }
    return 0;
}

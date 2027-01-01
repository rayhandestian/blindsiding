// plain.cpp -- a second, deliberately plain implementation of SPEC.md (C++ for speed only).
// No shortcuts: every position is a value (copied, never undone), every legal sorter move is tried,
// every adversary choice is tried.  The only device is a table from the complete literal position
// (revealed prefix, number taken, all stacks, number output) to its value.
// "out" is allowed only for the next number needed (SPEC: any other "out" has lost).
//
//   plain W k L n
//   plain R k L file
//   plain count k n
//
// Optional extra words after the arguments (all OFF unless given; they exist only so that family A,
// which is far too big for the shortcut-free search, can be decided by a second, separately written
// implementation of two of the fast program's shortcuts):
//   dead      a move putting a larger item directly on a smaller one in the last stack is not tried
//             (in the game and inside offline())
//   closed    before searching a position with unseen items: delete the unseen items, renumber what is
//             in the stacks and the visible window, and ask offline() whether that can be sorted at all;
//             if not, the position is lost.  offline() is its own plain search (all moves, own table).
//   outfirst  try "out", then shifts, then "take" (order only)
// The environment variable PLAIN_MAXPOS changes the memory guard (default 8000000 positions).
#include <cstdio>
#include <cstdlib>
#include <string>
#include <vector>
#include <unordered_map>
#include <fstream>
#include <sstream>
#include <algorithm>

struct Pos {
    std::vector<int> prefix;               // revealed items, in order
    int taken = 0;                         // prefix[0..taken) have been taken
    std::vector<std::vector<int>> stacks;  // back() is the top
    int out = 0;                           // output so far is 1..out
};

static int K, LOOK, N;
static bool useF = false;
static std::vector<std::vector<int>> Fam;
static std::unordered_map<std::string, bool> memo;

static std::string keyOf(const Pos& p) {
    std::string s;
    for (int x : p.prefix) s.push_back((char)('a' + x));
    s.push_back('|');
    s.push_back((char)('a' + p.taken));
    s.push_back((char)('a' + p.out));
    for (auto& st : p.stacks) {
        s.push_back('|');
        for (int x : st) s.push_back((char)('a' + x));
    }
    return s;
}

static bool optDead = false, optClosed = false, optOutFirst = false;
static size_t maxPos = 8000000;

// ---- offline(): can this fully known situation be sorted?  stacks + rest of queue, `out` items output,
// `total` items in all.  Plain search with its own table. ----
static std::unordered_map<std::string, bool> offMemo;
static bool offline(const std::vector<std::vector<int>>& stacks, const std::vector<int>& queue, int out, int total) {
    if (out == total) return true;
    std::string key;
    key.push_back((char)('a' + out));
    for (auto& st : stacks) { key.push_back('|'); for (int x : st) key.push_back((char)('a' + x)); }
    key.push_back('#');
    for (int x : queue) key.push_back((char)('a' + x));
    auto it = offMemo.find(key);
    if (it != offMemo.end()) return it->second;
    bool res = false;
    int k = (int)stacks.size();
    if (!stacks[k - 1].empty() && stacks[k - 1].back() == out + 1) {
        auto s2 = stacks; s2[k - 1].pop_back();
        res = offline(s2, queue, out + 1, total);
    }
    for (int i = 0; i + 1 < k && !res; i++)
        if (!stacks[i].empty()) {
            int x = stacks[i].back();
            if (optDead && i + 1 == k - 1 && !stacks[k - 1].empty() && x > stacks[k - 1].back()) continue;
            auto s2 = stacks; s2[i].pop_back(); s2[i + 1].push_back(x);
            res = offline(s2, queue, out, total);
        }
    if (!res && !queue.empty() && !(optDead && k == 1 && !stacks[0].empty() && queue.front() > stacks[0].back())) {
        auto s2 = stacks; s2[0].push_back(queue.front());
        std::vector<int> q2(queue.begin() + 1, queue.end());
        res = offline(s2, q2, out, total);
    }
    offMemo[key] = res;
    if (memo.size() + offMemo.size() > maxPos) { printf("ABORTED: more than %zu positions (memory guard)\n", maxPos); exit(7); }
    return res;
}

static std::unordered_map<std::string, std::vector<int>> nextCache;   // emptied whenever the family changes

// numbers the adversary may reveal next
static std::vector<int> allowedNext(const std::vector<int>& prefix) {
    std::vector<int> res;
    if (!useF) {
        for (int x = 1; x <= N; x++)
            if (std::find(prefix.begin(), prefix.end(), x) == prefix.end()) res.push_back(x);
        return res;
    }
    // (the answer depends on the prefix only, so it is remembered per prefix)
    auto& cache = nextCache;
    std::string pk;
    for (int x : prefix) pk.push_back((char)('a' + x));
    auto it = cache.find(pk);
    if (it != cache.end()) return it->second;
    size_t d = prefix.size();
    for (auto& tr : Fam) {
        if (!std::equal(prefix.begin(), prefix.end(), tr.begin())) continue;
        if (std::find(res.begin(), res.end(), tr[d]) == res.end()) res.push_back(tr[d]);
    }
    cache[pk] = res;
    return res;
}

static bool sorterWins(const Pos& p);

// sorter plays "take" in p: does he win whatever is revealed?
static bool takeWins(const Pos& p) {
    int need = std::min(N, p.taken + 1 + LOOK);   // revealed items required after the take
    std::vector<Pos> nexts;
    if ((int)p.prefix.size() >= need) nexts.push_back(p);
    else
        for (int x : allowedNext(p.prefix)) { Pos q = p; q.prefix.push_back(x); nexts.push_back(q); }
    if (nexts.empty()) { fprintf(stderr, "no continuation?\n"); exit(9); }
    for (Pos& q : nexts) {
        int x = q.prefix[q.taken];
        if (optDead && K == 1 && !q.stacks[0].empty() && x > q.stacks[0].back()) return false;
        q.stacks[0].push_back(x);
        q.taken++;
        if (!sorterWins(q)) return false;
    }
    return true;
}

static bool sorterWins(const Pos& p) {
    if (p.out == N) return true;
    std::string key = keyOf(p);
    auto it = memo.find(key);
    if (it != memo.end()) return it->second;
    if (optClosed && (int)p.prefix.size() < N) {
        // closed check: stacks + visible window, unseen items deleted, renumbered 1..cnt
        std::vector<int> present;
        for (auto& st : p.stacks) for (int x : st) present.push_back(x);
        for (size_t j = p.taken; j < p.prefix.size(); j++) present.push_back(p.prefix[j]);
        std::sort(present.begin(), present.end());
        auto rk = [&](int x) { return (int)(std::lower_bound(present.begin(), present.end(), x) - present.begin()) + 1; };
        std::vector<std::vector<int>> cs(K);
        for (int i = 0; i < K; i++) for (int x : p.stacks[i]) cs[i].push_back(rk(x));
        std::vector<int> cq;
        for (size_t j = p.taken; j < p.prefix.size(); j++) cq.push_back(rk(p.prefix[j]));
        if (!offline(cs, cq, 0, (int)present.size())) { memo[key] = false; return false; }
    }
    bool res = false;
    auto tryOut = [&]() {
        if (!res && !p.stacks[K - 1].empty() && p.stacks[K - 1].back() == p.out + 1) {
            Pos q = p;
            q.stacks[K - 1].pop_back(); q.out++;
            res = sorterWins(q);
        }
    };
    auto tryShifts = [&]() {
        for (int i = 0; i + 1 < K && !res; i++)
            if (!p.stacks[i].empty()) {
                int x = p.stacks[i].back();
                if (optDead && i + 1 == K - 1 && !p.stacks[K - 1].empty() && x > p.stacks[K - 1].back()) continue;
                Pos q = p;
                q.stacks[i].pop_back(); q.stacks[i + 1].push_back(x);
                res = sorterWins(q);
            }
    };
    auto tryTake = [&]() { if (!res && p.taken < N) res = takeWins(p); };
    if (optOutFirst) { tryOut(); tryShifts(); tryTake(); }
    else { tryTake(); tryShifts(); tryOut(); }
    memo[key] = res;
    if (memo.size() + offMemo.size() > maxPos) { printf("ABORTED: more than %zu positions (memory guard)\n", maxPos); exit(7); }
    return res;
}

static bool startWins(const Pos& p) {
    if ((int)p.prefix.size() >= std::min(LOOK, N)) return sorterWins(p);
    for (int x : allowedNext(p.prefix)) {
        Pos q = p; q.prefix.push_back(x);
        if (!startWins(q)) return false;
    }
    return true;
}

static bool game() {
    memo.clear();
    nextCache.clear();
    Pos p; p.stacks.assign(K, std::vector<int>());
    return startWins(p);
}

int main(int argc, char** argv) {
    while (argc > 4) {
        std::string a = argv[argc - 1];
        if (a == "dead") optDead = true; else if (a == "closed") optClosed = true; else if (a == "outfirst") optOutFirst = true;
        else break;
        argc--;
    }
    if (getenv("PLAIN_MAXPOS")) maxPos = (size_t)atoll(getenv("PLAIN_MAXPOS"));
    if (argc < 4) return 2;
    std::string cmd = argv[1];
    if (cmd == "W" && argc == 5) {
        K = atoi(argv[2]); LOOK = atoi(argv[3]); N = atoi(argv[4]); useF = false;
        bool w = game();
        printf("W(%d,%d,%d) = %s   positions=%zu\n", K, LOOK, N, w ? "TRUE" : "FALSE", memo.size());
    } else if (cmd == "R" && argc == 5) {
        K = atoi(argv[2]); LOOK = atoi(argv[3]); useF = true;
        std::ifstream in(argv[4]); std::string line;
        while (std::getline(in, line)) {
            std::istringstream ss(line); std::vector<int> v; int x;
            while (ss >> x) v.push_back(x);
            if (!v.empty()) Fam.push_back(v);
        }
        N = (int)Fam[0].size();
        bool w = game();
        printf("R(k=%d,L=%d,%s) = %s   positions=%zu\n", K, LOOK, argv[4],
               w ? "SOME SORTER SORTS ALL OF F" : "NO SORTER SORTS ALL OF F", memo.size());
    } else if (cmd == "count" && argc == 4) {
        K = atoi(argv[2]); N = atoi(argv[3]); useF = true; LOOK = N;
        std::vector<int> p(N);
        for (int i = 0; i < N; i++) p[i] = i + 1;
        long cnt = 0;
        do {
            Fam.assign(1, p);
            if (game()) cnt++;
        } while (std::next_permutation(p.begin(), p.end()));
        printf("sortable(k=%d,n=%d) = %ld\n", K, N, cnt);
    } else
        return 2;
    return 0;
}

//! Depth-first proof-number search for the same game.
//!
//! Proofs that the adversary wins tend to be small (one reply per sorter
//! option), proofs that the sorter wins are large (every train). This program
//! looks for whichever is cheaper and is mainly used to find adversary wins
//! at lengths the exhaustive solver cannot reach.
//!
//! "Proved" here means: the sorter loses. pn = proof number, dn = disproof number.

use solver::*;

const INF: u64 = u32::MAX as u64;
const ADV: u128 = 1u128 << 126;

struct TT {
    keys: Vec<u128>,
    pn: Vec<u32>,
    dn: Vec<u32>,
    mask: usize,
    count: usize,
}
impl TT {
    fn new(bits: u32) -> TT {
        let n = 1usize << bits;
        TT { keys: vec![0; n], pn: vec![0; n], dn: vec![0; n], mask: n - 1, count: 0 }
    }
    fn get(&self, key: u128) -> Option<(u64, u64)> {
        let mut i = hash128(key) as usize & self.mask;
        loop {
            let s = self.keys[i];
            if s == 0 {
                return None;
            }
            if s == key {
                return Some((self.pn[i] as u64, self.dn[i] as u64));
            }
            i = (i + 1) & self.mask;
        }
    }
    fn put(&mut self, key: u128, pn: u64, dn: u64) {
        if (self.count + 1) * 10 > self.keys.len() * 7 {
            self.grow();
        }
        let mut i = hash128(key) as usize & self.mask;
        loop {
            let s = self.keys[i];
            if s == 0 {
                self.keys[i] = key;
                self.pn[i] = pn.min(INF) as u32;
                self.dn[i] = dn.min(INF) as u32;
                self.count += 1;
                return;
            }
            if s == key {
                self.pn[i] = pn.min(INF) as u32;
                self.dn[i] = dn.min(INF) as u32;
                return;
            }
            i = (i + 1) & self.mask;
        }
    }
    fn grow(&mut self) {
        let ok = std::mem::take(&mut self.keys);
        let op = std::mem::take(&mut self.pn);
        let od = std::mem::take(&mut self.dn);
        let n = ok.len() * 2;
        self.keys = vec![0; n];
        self.pn = vec![0; n];
        self.dn = vec![0; n];
        self.mask = n - 1;
        self.count = 0;
        for j in 0..ok.len() {
            if ok[j] != 0 {
                let mut i = hash128(ok[j]) as usize & self.mask;
                while self.keys[i] != 0 {
                    i = (i + 1) & self.mask;
                }
                self.keys[i] = ok[j];
                self.pn[i] = op[j];
                self.dn[i] = od[j];
                self.count += 1;
            }
        }
    }
}

struct Pns {
    k: usize,
    ell: usize,
    sv: Solver,
    tt: TT,
    expansions: u64,
    budget: u64,
}

#[derive(Clone, Copy)]
struct Child {
    s: State,
    key: u128,
    pn: u64,
    dn: u64,
}

impl Pns {
    /// Numbers for a position with the sorter to move. Normalizes s.
    fn look_sorter(&mut self, s: &mut State) -> (u128, u64, u64) {
        s.normalize();
        if !self.sv.unloadable(s) {
            return (0, 0, INF);
        }
        if s.wlen == 0 && s.rem == 0 {
            return (0, INF, 0);
        }
        let key = s.pack();
        match self.tt.get(key) {
            Some((p, d)) => (key, p, d),
            None => (key, 1, 1),
        }
    }

    fn adversary_children(&mut self, c: &State) -> Vec<Child> {
        let mut out = Vec::new();
        if self.ell == 0 {
            let mut r = c.rem;
            while r != 0 {
                let b = 31 - r.leading_zeros();
                r &= !(1u32 << b);
                let mut t = *c;
                t.rem &= !(1u32 << b);
                t.push(0, (b + 1) as u8);
                let (key, pn, dn) = self.look_sorter(&mut t);
                out.push(Child { s: t, key, pn, dn });
            }
        } else {
            let mut t = *c;
            let x = t.win[0];
            for b in 1..t.wlen as usize {
                t.win[b - 1] = t.win[b];
            }
            t.wlen -= 1;
            t.push(0, x);
            if t.rem == 0 {
                let (key, pn, dn) = self.look_sorter(&mut t);
                out.push(Child { s: t, key, pn, dn });
            } else {
                let mut r = t.rem;
                while r != 0 {
                    let b = 31 - r.leading_zeros();
                    r &= !(1u32 << b);
                    let mut u = t;
                    u.rem &= !(1u32 << b);
                    u.win[u.wlen as usize] = (b + 1) as u8;
                    u.wlen += 1;
                    let (key, pn, dn) = self.look_sorter(&mut u);
                    out.push(Child { s: u, key, pn, dn });
                }
            }
        }
        out
    }

    /// Sorter to move: all options must lose for the position to be proved.
    fn mid_sorter(&mut self, s: &State, key: u128, th_pn: u64, th_dn: u64) -> (u64, u64) {
        self.expansions += 1;
        let cands = self.sv.candidates(s, false);
        let mut ch: Vec<Child> = Vec::with_capacity(cands.len());
        for c in cands.iter() {
            let ckey = c.pack() | ADV;
            let (pn, dn) = self.tt.get(ckey).unwrap_or((1, 1));
            ch.push(Child { s: *c, key: ckey, pn, dn });
        }
        loop {
            let mut pn_sum: u64 = 0;
            let mut dn_min: u64 = INF;
            let mut best = 0;
            let mut dn2: u64 = INF;
            for (i, c) in ch.iter().enumerate() {
                pn_sum = (pn_sum + c.pn).min(INF);
                if c.dn < dn_min {
                    dn2 = dn_min;
                    dn_min = c.dn;
                    best = i;
                } else if c.dn < dn2 {
                    dn2 = c.dn;
                }
            }
            if pn_sum >= th_pn || dn_min >= th_dn || self.expansions >= self.budget {
                self.tt.put(key, pn_sum, dn_min);
                return (pn_sum, dn_min);
            }
            let c = ch[best];
            let c_th_dn = th_dn.min(dn2 + 1);
            let c_th_pn = if th_pn >= INF { INF } else { th_pn - (pn_sum - c.pn) };
            let (p, d) = self.mid_adv(&c.s, c.key, c_th_pn, c_th_dn);
            ch[best].pn = p;
            ch[best].dn = d;
        }
    }

    /// Adversary to choose: one choice that makes the sorter lose is enough.
    fn mid_adv(&mut self, c: &State, key: u128, th_pn: u64, th_dn: u64) -> (u64, u64) {
        let mut ch = self.adversary_children(c);
        loop {
            let mut dn_sum: u64 = 0;
            let mut pn_min: u64 = INF;
            let mut best = 0;
            let mut pn2: u64 = INF;
            for (i, c) in ch.iter().enumerate() {
                dn_sum = (dn_sum + c.dn).min(INF);
                if c.pn < pn_min {
                    pn2 = pn_min;
                    pn_min = c.pn;
                    best = i;
                } else if c.pn < pn2 {
                    pn2 = c.pn;
                }
            }
            if pn_min >= th_pn || dn_sum >= th_dn || self.expansions >= self.budget {
                self.tt.put(key, pn_min, dn_sum);
                return (pn_min, dn_sum);
            }
            let b = ch[best];
            let b_th_pn = th_pn.min(pn2 + 1);
            let b_th_dn = if th_dn >= INF { INF } else { th_dn - (dn_sum - b.dn) };
            let (p, d) = self.mid_sorter(&b.s, b.key, b_th_pn, b_th_dn);
            ch[best].pn = p;
            ch[best].dn = d;
        }
    }


    /// After the root has been proved lost for the sorter: walk the proof and
    /// write down every train the adversary might end up presenting. Against
    /// each sorter option the adversary's reply is the first proved one.
    /// `rev` holds the revealed items in original labels.
    fn trains(
        &mut self,
        s: &State,
        n: usize,
        rev: &mut Vec<u8>,
        out: &mut std::collections::BTreeSet<Vec<u8>>,
        limit: usize,
    ) {
        if out.len() >= limit {
            return;
        }
        // s is normalized and proved, or dead
        if !self.sv.unloadable(s) {
            let mut full = rev.clone();
            for v in 1..=n as u8 {
                if !full.contains(&v) {
                    full.push(v);
                }
            }
            out.insert(full);
            return;
        }
        let cands = self.sv.candidates(s, false);
        for c in cands.iter() {
            let kids = self.adversary_children(c);
            // which value was revealed for each child: same order as adversary_children
            let mut vals: Vec<u8> = Vec::new();
            if self.ell == 0 {
                let mut r = c.rem;
                while r != 0 {
                    let b = 31 - r.leading_zeros();
                    r &= !(1u32 << b);
                    vals.push((b + 1) as u8 + c.out);
                }
            } else if c.rem == 0 {
                vals.push(0);
            } else {
                let mut r = c.rem;
                while r != 0 {
                    let b = 31 - r.leading_zeros();
                    r &= !(1u32 << b);
                    vals.push((b + 1) as u8 + c.out);
                }
            }
            let mut found = false;
            for (i, kid) in kids.iter().enumerate() {
                if kid.pn == 0 {
                    if vals[i] != 0 {
                        rev.push(vals[i]);
                    }
                    let ks = kid.s;
                    self.trains(&ks, n, rev, out, limit);
                    if vals[i] != 0 {
                        rev.pop();
                    }
                    found = true;
                    break;
                }
            }
            assert!(found, "proof incomplete");
        }
    }

    /// Root: the adversary picks the first window (nothing to pick when blind).
    fn root(&mut self, n: usize) -> (u64, u64) {
        let s0 = State::new(self.k, n);
        let mut starts: Vec<State> = Vec::new();
        if self.ell == 0 {
            starts.push(s0);
        } else {
            let w = self.ell.min(n);
            let mut stack = vec![(s0, w)];
            while let Some((s, left)) = stack.pop() {
                if left == 0 {
                    starts.push(s);
                    continue;
                }
                let mut r = s.rem;
                while r != 0 {
                    let b = 31 - r.leading_zeros();
                    r &= !(1u32 << b);
                    let mut t = s;
                    t.rem &= !(1u32 << b);
                    t.win[t.wlen as usize] = (b + 1) as u8;
                    t.wlen += 1;
                    stack.push((t, left - 1));
                }
            }
        }
        let mut ch: Vec<Child> = Vec::new();
        for s in starts.iter() {
            let mut t = *s;
            let (key, pn, dn) = self.look_sorter(&mut t);
            ch.push(Child { s: t, key, pn, dn });
        }
        loop {
            let mut dn_sum: u64 = 0;
            let mut pn_min: u64 = INF;
            let mut best = 0;
            let mut pn2: u64 = INF;
            for (i, c) in ch.iter().enumerate() {
                dn_sum = (dn_sum + c.dn).min(INF);
                if c.pn < pn_min {
                    pn2 = pn_min;
                    pn_min = c.pn;
                    best = i;
                } else if c.pn < pn2 {
                    pn2 = c.pn;
                }
            }
            if pn_min == 0 || pn_min >= INF || self.expansions >= self.budget {
                return (pn_min, dn_sum);
            }
            let b = ch[best];
            let (p, d) = self.mid_sorter(&b.s, b.key, (pn2 + 1).min(INF), INF);
            ch[best].pn = p;
            ch[best].dn = d;
        }
    }
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    if args.len() < 5 {
        eprintln!("usage: pns K ELL N BUDGET(expansions)");
        std::process::exit(2);
    }
    let k: usize = args[1].parse().unwrap();
    let ell: usize = args[2].parse().unwrap();
    let n: usize = args[3].parse().unwrap();
    let budget: u64 = args[4].parse().unwrap();
    let mut p = Pns { k, ell, sv: Solver::new(k, ell), tt: TT::new(20), expansions: 0, budget };
    let t = std::time::Instant::now();
    let (pn, dn) = p.root(n);
    let verdict = if pn == 0 {
        "L"
    } else if dn == 0 || pn >= INF {
        "W"
    } else {
        "?"
    };
    if pn == 0 && args.len() > 5 && ell == 0 {
        // write the adversary's trains
        let mut out = std::collections::BTreeSet::new();
        let mut rev: Vec<u8> = Vec::new();
        let mut s0 = State::new(k, n);
        s0.normalize();
        p.trains(&s0, n, &mut rev, &mut out, 50_000_000);
        use std::io::Write;
        let mut f = std::io::BufWriter::new(std::fs::File::create(&args[5]).unwrap());
        for t in out.iter() {
            let strs: Vec<String> = t.iter().map(|v| v.to_string()).collect();
            writeln!(f, "{}", strs.join(" ")).unwrap();
        }
        eprintln!("wrote {} trains to {}", out.len(), args[5]);
    }
    println!(
        "pns k={} l={} n={} {} pn={} dn={} expansions={} table={} secs={:.2}",
        k,
        ell,
        n,
        verdict,
        pn,
        dn,
        p.expansions,
        p.tt.count,
        t.elapsed().as_secs_f64()
    );
}

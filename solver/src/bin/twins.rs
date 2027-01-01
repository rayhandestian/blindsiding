//! Two stacks. Twins: two sortable trains that differ only in the order of
//! their last two items and that need opposite first decisions (leave the
//! first item on stack 1, or move it to stack 2, before the second is taken).
//! If twins of length n exist, lookahead n-3 is not enough: c(2, n-3) = n.

use solver::*;

fn decide(sv: &mut Solver, p: &[u8]) -> u8 {
    // bit 0: "stay" works, bit 1: "move" works
    let n = p.len();
    if sv.memo.count > 20_000_000 {
        sv.memo = Table::new(16);
    }
    let mut res = 0u8;
    for dec in 0..2 {
        let mut s = State::new(2, n);
        s.rem = 0;
        if dec == 0 {
            s.push(0, p[0]);
            s.push(0, p[1]);
        } else {
            s.push(1, p[0]);
            s.push(0, p[1]);
        }
        for i in 2..n {
            s.win[i - 2] = p[i];
        }
        s.wlen = (n - 2) as u8;
        if sv.win(&s) {
            res |= 1 << dec;
        }
    }
    if p[0] == 1 && res != 0 {
        res = 3;
    }
    res
}

fn rec(sv: &mut Solver, p: &mut Vec<u8>, used: &mut Vec<bool>, n: usize, found: &mut u64, sortable: &mut u64, show: &mut u32) {
    if p.len() == n - 2 {
        let rest: Vec<u8> = (1..=n as u8).filter(|&v| !used[v as usize]).collect();
        let mut a = p.clone();
        a.push(rest[0]);
        a.push(rest[1]);
        let mut b = p.clone();
        b.push(rest[1]);
        b.push(rest[0]);
        let da = decide(sv, &a);
        let db = decide(sv, &b);
        if da != 0 {
            *sortable += 1;
        }
        if db != 0 {
            *sortable += 1;
        }
        if da != 0 && db != 0 && (da & db) == 0 {
            *found += 1;
            if *show > 0 {
                *show -= 1;
                println!("  twins: {:?} ({})  {:?} ({})", a, da, b, db);
            }
        }
        return;
    }
    for v in 1..=n {
        if !used[v] {
            used[v] = true;
            p.push(v as u8);
            rec(sv, p, used, n, found, sortable, show);
            p.pop();
            used[v] = false;
        }
    }
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let nmin: usize = args[1].parse().unwrap();
    let nmax: usize = args[2].parse().unwrap();
    for n in nmin..=nmax {
        let t = std::time::Instant::now();
        let mut sv = Solver::new(2, n);
        let mut found = 0u64;
        let mut sortable = 0u64;
        let mut show = 20u32;
        let mut p = Vec::new();
        let mut used = vec![false; n + 1];
        rec(&mut sv, &mut p, &mut used, n, &mut found, &mut sortable, &mut show);
        println!("twins n={} sortable={} twin_pairs={} secs={:.1}", n, sortable, found, t.elapsed().as_secs_f64());
    }
}

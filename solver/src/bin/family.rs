//! Check a family of trains: can any sorter with K stacks and lookahead ELL
//! sort every train in FILE (one train per line)? With a second file name,
//! also shrink the family: first keep only trains the adversary needs against
//! each sorter option, then drop trains one at a time while the sorter still loses.

use solver::promise::*;
use std::io::Write;

fn read(path: &str) -> Vec<Vec<u8>> {
    std::fs::read_to_string(path)
        .unwrap()
        .lines()
        .filter(|l| !l.trim().is_empty())
        .map(|l| l.split_whitespace().map(|x| x.parse().unwrap()).collect())
        .collect()
}

fn loses(k: usize, ell: usize, trains: &[Vec<u8>]) -> bool {
    let n = trains[0].len();
    let mut p = Promise::new(k, ell, n);
    p.set_trains(trains);
    !p.sorter_wins()
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    if args.len() < 4 {
        eprintln!("usage: family K ELL FILE [OUT]");
        std::process::exit(2);
    }
    let k: usize = args[1].parse().unwrap();
    let ell: usize = args[2].parse().unwrap();
    let mut trains = read(&args[3]);
    let n = trains[0].len();
    let t = std::time::Instant::now();
    let l = loses(k, ell, &trains);
    println!(
        "{} trains of length {}, k={}, lookahead {}: {} ({:.1}s)",
        trains.len(),
        n,
        k,
        ell,
        if l { "no sorter sorts them all" } else { "SOME SORTER SORTS THEM ALL" },
        t.elapsed().as_secs_f64()
    );
    if !l {
        std::process::exit(1);
    }
    if args.len() > 4 {
        // shrink by re-collection until stable
        loop {
            let mut p = Promise::new(k, ell, n);
            p.set_trains(&trains);
            assert!(!p.sorter_wins());
            let fam = p.family();
            eprintln!("re-collected: {} -> {}", trains.len(), fam.len());
            if fam.len() >= trains.len() {
                break;
            }
            trains = fam;
        }
        // then drop blocks of trains, halving the block size down to one
        let budget: f64 = std::env::var("BUDGET_SECS").ok().and_then(|v| v.parse().ok()).unwrap_or(1e18);
        let mut block = (trains.len() / 8).max(1);
        let mut complete = false;
        'outer: loop {
            let mut i = 0;
            while i < trains.len() {
                if t.elapsed().as_secs_f64() > budget {
                    break 'outer;
                }
                let hi = (i + block).min(trains.len());
                let mut cand = trains.clone();
                cand.drain(i..hi);
                if !cand.is_empty() && loses(k, ell, &cand) {
                    trains = cand;
                    eprintln!("  block {}: down to {}", block, trains.len());
                } else {
                    i = hi;
                }
            }
            if block == 1 {
                complete = true;
                break;
            }
            block = (block / 2).max(1);
        }
        println!(
            "{}",
            if complete { "no single train can be dropped" } else { "stopped early: the family may not be minimal" }
        );
        let mut f = std::fs::File::create(&args[4]).unwrap();
        for t in trains.iter() {
            let s: Vec<String> = t.iter().map(|v| v.to_string()).collect();
            writeln!(f, "{}", s.join(" ")).unwrap();
        }
        println!("minimal family: {} trains written to {}", trains.len(), args[4]);
    }
}

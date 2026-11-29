// check PACKAGES TREE: every file of TREE that Sublime Text would give one
// of this package's syntaxes (by its name, then its first line) is parsed
// whole, and none may end inside a region (a string, a block, a recipe)
// it opened: the scope stack after the last line is the syntax's alone.
use std::fs;
use std::io::{BufRead, BufReader};
use syntect::parsing::{ParseState, ScopeStack, SyntaxSetBuilder};
use walkdir::WalkDir;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    if args.len() != 3 {
        eprintln!("usage: check PACKAGES TREE");
        std::process::exit(2);
    }
    let mut b = SyntaxSetBuilder::new();
    b.add_from_folder(&args[1], true).expect("loading the syntaxes");
    let ss = b.build();
    let ours = ["source.limbo", "source.inferno-sh", "source.mk"];
    let (mut files, mut open) = (std::collections::BTreeMap::new(), Vec::new());
    for e in WalkDir::new(&args[2]).into_iter().filter_entry(|e| !e.file_name().to_string_lossy().starts_with('.')) {
        let e = e.unwrap();
        if !e.file_type().is_file() {
            continue;
        }
        let syn = match ss.find_syntax_for_file(e.path()) {
            Ok(Some(s)) => s,
            _ => continue,
        };
        let scope = syn.scope.to_string();
        if !ours.contains(&scope.as_str()) {
            continue;
        }
        let mut st = ParseState::new(syn);
        let mut stack = ScopeStack::new();
        let f = match fs::File::open(e.path()) { Ok(f) => f, Err(_) => continue };
        let mut r = BufReader::new(f);
        let mut buf = Vec::new();
        let mut ok = true;
        loop {
            buf.clear();
            match r.read_until(b'\n', &mut buf) {
                Ok(0) => break,
                Ok(_) => {}
                Err(_) => { ok = false; break }
            }
            let mut line = String::from_utf8_lossy(&buf).into_owned();
            if !line.ends_with('\n') {
                line.push('\n');
            }
            match st.parse_line(&line, &ss) {
                Ok(ops) => for (_, op) in ops { stack.apply(&op).unwrap(); },
                Err(err) => { open.push(format!("{}: {}", e.path().display(), err)); ok = false; break }
            }
        }
        *files.entry(scope.clone()).or_insert(0) += 1;
        if ok && stack.len() > 1 {
            let s: Vec<String> = stack.as_slice()[1..].iter().map(|s| s.to_string()).collect();
            open.push(format!("{}: ends inside {}", e.path().display(), s.join(" ")));
        }
    }
    println!("files: {:?}", files);
    for o in &open {
        println!("FAIL {}", o);
    }
    std::process::exit(if open.is_empty() && !files.is_empty() { 0 } else { 1 });
}

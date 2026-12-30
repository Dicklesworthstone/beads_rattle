//! `shell/src/yaml.rt` against `serde_yml::from_str::<Value>` (serde_norway 0.9.42), which it stands for: the same value, or the
//! same words of the error, for every text. See assemble.sh.
use serde_yml::Value as Theirs;
use std::collections::BTreeMap;
use std::io::BufRead;
use std::panic::catch_unwind;

#[path = "port/brerror.rs"]
mod brerror;
#[path = "port/jsonlerr.rs"]
mod jsonlerr;
#[path = "port/yaml.rs"]
#[allow(dead_code)]
mod yaml;
use yaml::Value as Ours;

fn words(bytes: &[u8]) -> String {
    format!("{:?}", String::from_utf8_lossy(bytes))
}

fn theirs(value: &Theirs, out: &mut String) {
    match value {
        Theirs::Null => out.push_str("null"),
        Theirs::Bool(b) => out.push_str(&b.to_string()),
        Theirs::Number(n) => out.push_str(&format!("{}{n}", if n.is_f64() { "f" } else { "i" })),
        Theirs::String(s) => out.push_str(&format!("{s:?}")),
        Theirs::Sequence(items) => {
            out.push('[');
            for item in items {
                theirs(item, out);
                out.push(',');
            }
            out.push(']');
        }
        Theirs::Mapping(map) => {
            out.push('{');
            for (key, value) in map {
                theirs(key, out);
                out.push(':');
                theirs(value, out);
                out.push(',');
            }
            out.push('}');
        }
        Theirs::Tagged(tagged) => {
            out.push_str(&format!("<{:?}>", tagged.tag.to_string()));
            theirs(&tagged.value, out);
        }
    }
}

fn ours(value: &Ours, out: &mut String) {
    match value {
        Ours::Null => out.push_str("null"),
        Ours::Bool(b) => out.push_str(&b.to_string()),
        Ours::Whole(n) => out.push_str(&format!("i{}", String::from_utf8_lossy(n))),
        Ours::Float(n) => out.push_str(&format!("f{}", String::from_utf8_lossy(n))),
        Ours::Text(s) => out.push_str(&words(s)),
        Ours::List(items) => {
            out.push('[');
            for item in items {
                ours(item, out);
                out.push(',');
            }
            out.push(']');
        }
        Ours::Map(map) => {
            out.push('{');
            for (key, value) in map {
                ours(key, out);
                out.push(':');
                ours(value, out);
                out.push(',');
            }
            out.push('}');
        }
        Ours::Tagged(tag, inner) => {
            // `Tag` shows itself with one `!`, whether or not it has one
            let name = String::from_utf8_lossy(tag).into_owned();
            let shown = match name.strip_prefix('!') {
                Some("") | None => name.clone(),
                Some(rest) => rest.to_string(),
            };
            out.push_str(&format!("<{:?}>", format!("!{shown}")));
            for value in inner {
                ours(value, out);
            }
        }
    }
}

fn their_answer(text: &str) -> String {
    let got = catch_unwind(|| match serde_yml::from_str::<Theirs>(text) {
        Ok(value) => {
            let mut out = String::new();
            theirs(&value, &mut out);
            out
        }
        Err(err) => format!("error: {err}"),
    });
    got.unwrap_or_else(|_| "panic".to_string())
}

fn our_answer(text: &str) -> String {
    let got = catch_unwind(|| match yaml::read(text.as_bytes()) {
        Ok(value) => {
            let mut out = String::new();
            ours(&value, &mut out);
            out
        }
        Err(err) => format!("error: {err}"),
    });
    got.unwrap_or_else(|_| "panic".to_string())
}

/// The words of an error without its places, names and values, to count the kinds that were met.
fn kind(answer: &str) -> String {
    let Some(said) = answer.strip_prefix("error: ") else { return "a value".to_string() };
    for whole in ["duplicate entry with key", "duplicate entry with null key", "duplicate entry in YAML map", "invalid value", "invalid type"] {
        if said.contains(whole) {
            return whole.to_string();
        }
    }
    let mut out = String::new();
    let mut rest = said;
    while let Some(at) = rest.find(" at line ").or_else(|| rest.find(" at position ")) {
        out.push_str(&rest[..at]);
        rest = rest[at..].find(", ").map_or("", |end| &rest[at + end..]);
    }
    out.push_str(rest);
    out
}

struct Lcg(u64);
impl Lcg {
    fn next(&mut self) -> u64 {
        self.0 = self.0.wrapping_mul(6364136223846793005).wrapping_add(1442695040888963407);
        self.0 >> 33
    }
    fn below(&mut self, count: usize) -> usize {
        (self.next() as usize) % count
    }
    fn pick<'a>(&mut self, items: &[&'a str]) -> &'a str {
        items[self.below(items.len())]
    }
}

const PIECES: &[&str] = &[
    "a", "b", "key", "a: ", "b: ", "a:", ": ", ":", " ", "  ", "   ", "\t", "\n", "\n", "\n", "\n  ", "\n    ", "\n- ", "- ", "-", "? ", "?", "[", "]",
    "{", "}", ",", ", ", "'", "\"", "\\", "\\n", "\\x41", "\\u00e9", "\\U0001F600", "\\ud800", "\\q", "\\\n", "|", ">", "|-", ">+", "|2", ">1-", "|0", "|+3",
    "#", " #", "# c\n", "&a ", "&b ", "&a", "*a", "*b", "*a ", "!", "! ", "!x ", "!!str ", "!!int ", "!!float ", "!!bool ", "!!null ", "!!seq ", "!<tag:x> ",
    "!<!y> ", "!e!z ", "!%41 ", "!%c3%a9 ", "!%c3 ", "!%ff ", "!%00 ", "%", "%YAML 1.1\n", "%YAML 1.2\n", "%YAML 1.3\n", "%YAML 1\n", "%YAML x\n",
    "%YAML 1234567890.1\n", "%TAG !e! tag:e,\n", "%TAG ! !x\n", "%TAG !e !f\n", "%TAG x\n", "%TAG !e!\n", "%FOO\n", "%F&\n", "% \n", "---", "---\n", "--- ", "\n---\n",
    "...", "\n...\n", "@", "`", "~", "null", "Null", "NULL", "true", "True", "TRUE", "false", "False", "FALSE", "yes", "1", "-1", "+1", "0", "-0",
    "007", "-07", "0x1F", "0o17", "0b101", "-0x1f", "1.5", "1.50", "1e3", "1E400", "1e-400", "-0.0", "0.0", ".5", "5.", "1_000", ".inf", "-.Inf", "+.INF", ".nan", ".", "+",
    "18446744073709551615", "18446744073709551616", "-9223372036854775808", "-9223372036854775809", "340282366920938463463374607431768211455", "340282366920938463463374607431768211456",
    "-170141183460469231731687303715884105728", "-170141183460469231731687303715884105729", "123456789012345678901234567890.5", "é", "日本", "\u{1F600}", "\u{85}",
    "\u{2028}", "\u{2029}", "\u{a0}", "\u{FEFF}", "\u{7f}", "\u{1}", "\0", "\u{FFFE}", "\r\n", "\r", "<<: ", "\u{200b}", "'it''s'", "\"q\"", "\"a\\tb\"", "x y", "a#b", "a:b",
];

const LINES: &[&str] = &[
    "workflow:", "  strict: true", "  required_fields:", "    handoff: [a, b]", "    closed:", "      - ci_green", "      - reviewed", "issue_prefix: br", "actor: \"me\"",
    "no-db: false", "sync:", "  auto_import: 'yes'", "  auto_import: no", "lock-timeout: 30000", "- one", "- two: 2", "  three: 3", "- - nested", "text: |", "  a line", "   deeper",
    "", "  last", "folded: >-", "  one", "  two", "", "  # not a comment", "# a comment", "list: [1, 2.5, ~, true]", "map: {a: 1, 'b': \"2\", c}", "? complex", ": value",
    "same: 1", "same: 2", "&top base: &b {x: 1}", "copy: *b", "copy: *top", "*top : again", "big: 99999999999999999999", "    limits:", "      - {type: bug, max: 3}", "\ttab: 1", "end: ",
    "'quoted key': 1", "\"quoted\\tkey\": 2", "plain text over", "  two lines", "url: http://x.y/z?q=1#frag", "time: 12:30:45", "date: 2026-12-27", "a: b: c", "x: [", "y: ]", "z: {", "...", "---",
    "%YAML 1.1", "k: !!int 5", "k2: !!int five", "k3: !!bool maybe", "k4: !custom {a: 1}", "k5: !!null x", "k6: !!float z", "neg: -99999999999999999999", "? [a, b]", "? {a: 1}",
];

/// A text of pieces, one of lines, or one of these with some characters gone, doubled or changed.
fn text(rng: &mut Lcg) -> String {
    let mut out = String::new();
    let way = rng.below(10);
    if way < 4 {
        for _ in 0..1 + rng.below(12) {
            out.push_str(rng.pick(PIECES));
        }
    } else {
        for _ in 0..1 + rng.below(9) {
            let line = rng.pick(LINES);
            if rng.below(6) == 0 {
                out.push_str(rng.pick(&[" ", "  ", "    ", "- ", "? ", "\t"]));
            }
            out.push_str(line);
            out.push_str(if rng.below(20) == 0 { rng.pick(&["\r\n", "\r", "", " \n", "\u{85}", "\u{2028}"]) } else { "\n" });
        }
        if way > 6 {
            for _ in 0..1 + rng.below(3) {
                let mut signs: Vec<char> = out.chars().collect();
                if signs.is_empty() {
                    break;
                }
                let at = rng.below(signs.len());
                match rng.below(4) {
                    0 => drop(signs.remove(at)),
                    1 => signs.insert(at, signs[at]),
                    2 => {
                        for (n, c) in rng.pick(PIECES).chars().enumerate() {
                            signs.insert(at + n, c);
                        }
                    }
                    _ => signs[at] = rng.pick(PIECES).chars().next().unwrap(),
                }
                out = signs.into_iter().collect();
            }
        }
    }
    // The library reads in pieces of 16384 bytes, and a key has to end within 1024
    match rng.below(200) {
        0 => {
            let sign = rng.pick(&["x", "é", "日", "\u{1F600}"]);
            let count = (16384 - 40 + rng.below(60)) / sign.len();
            out = format!("# {}\n{out}", sign.repeat(count));
        }
        1 => {
            let long = "k".repeat(1000 + rng.below(50));
            out = format!("{out}{}{long}: 1\n", rng.pick(&["", "- ", "[", "\"", "{", "'"]));
        }
        2 => {
            let deep = 120 + rng.below(20);
            out = match rng.below(4) {
                0 => "[".repeat(deep) + &"]".repeat(deep),
                1 => "- ".repeat(deep) + &out,
                2 => format!("{}1{}", "{a: ".repeat(deep), "}".repeat(deep)),
                _ => format!("a: {}", "[".repeat(deep)),
            };
        }
        3 => out = "a: &a [x]\nb: &b [*a, *a, *a, *a, *a, *a, *a, *a]\nc: &c [*b, *b, *b, *b, *b, *b, *b, *b]\nd: &d [*c, *c, *c, *c, *c, *c, *c, *c]\ne: [*d, *d, *d, *d, *d, *d]\n".to_string(),
        4 => out = format!("&r [{}*r]", rng.pick(&["", "1, ", "x: "])),
        _ => {}
    }
    out
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    std::panic::set_hook(Box::new(|_| {}));
    let (mut count, mut differ, mut panics) = (0u64, 0u64, 0u64);
    let mut kinds: BTreeMap<String, u64> = BTreeMap::new();
    if args == ["--files"] {
        let (mut unread, mut faults) = (0u64, 0u64);
        for path in std::io::stdin().lock().lines().map_while(Result::ok) {
            let Ok(text) = std::fs::read_to_string(&path) else {
                unread += 1;
                continue;
            };
            count += 1;
            let answer = their_answer(&text);
            faults += u64::from(answer.starts_with("error: "));
            differ += u64::from(answer != our_answer(&text));
        }
        println!("{count} files, {faults} that br can't read, {unread} not UTF-8 or not there, {differ} differ");
        std::process::exit(i32::from(differ != 0));
    }
    let [seed, number] = args.as_slice() else {
        eprintln!("usage: yamlwords SEED COUNT | yamlwords --files < PATHS");
        std::process::exit(2);
    };
    let (Ok(seed), Ok(number)) = (seed.parse::<u64>(), number.parse::<u64>()) else {
        eprintln!("error: SEED and COUNT are numbers");
        std::process::exit(2);
    };
    let mut rng = Lcg(seed);
    let mut shown: BTreeMap<(String, String), u64> = BTreeMap::new();
    for _ in 0..number {
        let text = text(&mut rng);
        let answer = their_answer(&text);
        count += 1;
        if answer == "panic" {
            // br would die here. The port has no answer to give for it
            panics += 1;
            continue;
        }
        *kinds.entry(kind(&answer)).or_default() += 1;
        let ours = our_answer(&text);
        if answer != ours {
            differ += 1;
            let seen = shown.entry((kind(&answer), kind(&ours))).or_default();
            *seen += 1;
            if *seen <= 2 && shown.len() < 30 {
                println!("text {}\n  br    {}\n  port  {}", clip(&format!("{text:?}")), clip(&answer), clip(&ours));
            }
        }
    }
    println!("met:");
    for (kind, times) in &kinds {
        println!("  {times:>9}  {kind}");
    }
    println!("{count} texts, {} kinds of answers, {panics} on which the library panics, {differ} differ", kinds.len());
    std::process::exit(i32::from(differ != 0));
}

fn clip(text: &str) -> String {
    if text.len() <= 600 {
        return text.to_string();
    }
    let short: String = text.chars().take(560).collect();
    format!("{short}.. ({} bytes)", text.len())
}

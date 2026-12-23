
fn yaml_scalar_to_string(value: &serde_yml::Value) -> Option<String> {
    match value {
        serde_yml::Value::Bool(v) => Some(v.to_string()),
        serde_yml::Value::Number(n) => Some(n.to_string()),
        serde_yml::Value::String(s) => Some(s.clone()),
        serde_yml::Value::Null | serde_yml::Value::Sequence(_) | serde_yml::Value::Mapping(_) => None,
        serde_yml::Value::Tagged(tagged) => yaml_scalar_to_string(&tagged.value),
    }
}

fn flatten_yaml(value: &serde_yml::Value, prefix: &str, out: &mut Vec<String>) {
    match value {
        serde_yml::Value::Mapping(map) => {
            for (key, value) in map {
                let Some(key_str) = key.as_str() else { continue };
                let next = if prefix.is_empty() { key_str.to_string() } else { format!("{prefix}.{key_str}") };
                flatten_yaml(value, &next, out);
            }
        }
        serde_yml::Value::Sequence(_) => out.push(prefix.to_string()),
        _ => {
            if yaml_scalar_to_string(value).is_some() {
                out.push(prefix.to_string());
            }
        }
    }
}

/// br's keys, normalized as get_startup_value looks them up. Err if br can't read the file.
fn br_keys(text: &str) -> Result<BTreeSet<String>, ()> {
    let value: serde_yml::Value = serde_yml::from_str(text).map_err(|_| ())?;
    let mut out = Vec::new();
    flatten_yaml(&value, "", &mut out);
    Ok(out.into_iter().map(|k| k.trim().to_lowercase().replace('_', "-")).collect())
}

const MATTER: [&str; 21] = [
    "actor", "no-auto-import", "no.auto.import", "sync.auto-import", "sync.auto.import", "no-db", "no.db", "db", "database",
    "lock-timeout", "lock.timeout", "no-auto-flush", "no.auto.flush", "sync.auto-flush", "sync.auto.flush", "no-history",
    "no.history", "sync.history-enabled", "sync.history.enabled", "inherited-context", "issue-prefix",
];

struct Lcg(u64);
impl Lcg {
    fn next(&mut self) -> u64 {
        self.0 = self.0.wrapping_mul(6364136223846793005).wrapping_add(1442695040888963407);
        self.0 >> 33
    }
    fn pick<'a>(&mut self, items: &[&'a str]) -> &'a str {
        items[(self.next() as usize) % items.len()]
    }
}

/// A whole number at a limit of the parser's (i64, u64, i128, u128) or near it, in one of its bases, perhaps with a sign,
/// zeros before it, one more digit, or a sign that makes it a text.
fn number(rng: &mut Lcg) -> String {
    let limit = [1u128 << 63, 1 << 64, 1 << 127, u128::MAX, 1_000_000_000_000_000_000][(rng.next() % 5) as usize];
    let value = limit.saturating_sub(2).saturating_add(u128::from(rng.next() % 4));
    let digits = match rng.next() % 6 {
        0 => format!("0x{value:x}"),
        1 => format!("0o{value:o}"),
        2 => format!("0b{value:b}"),
        _ => value.to_string(),
    };
    let digits = match rng.next() % 12 {
        0 => format!("{digits}7"),
        1 => format!("00{digits}"),
        2 => format!("{digits}_0"),
        3 => format!("{digits}.5"),
        _ => digits,
    };
    format!("{}{digits}", rng.pick(&["", "", "", "+", "-"]))
}

/// One of `texts`, or now and then such a number.
fn scalar(rng: &mut Lcg, texts: &[&str]) -> String {
    if rng.next() % 6 == 0 { number(rng) } else { rng.pick(texts).to_string() }
}

/// Valid YAML by construction: maps, lists, texts after `|`, flow lists and scalars, nested up to 3 deep.
fn render(rng: &mut Lcg, depth: usize, indent: usize, out: &mut String) {
    let keys = ["actor", "Actor", "no-db", "no_db", "sync", "auto_flush", "history_enabled", "db", "issue_prefix", "a", "b",
        "x-y", "\"actor\"", "'no-db'", "lock-timeout", "no-auto-import", "inherited_context", "sync-branch", "\"\""];
    let scalars = ["1", "true", "carol", "\"q\"", "'s'", "x # c", "~", "null", "http://x", "a b", "'it''s'", "-x", "0.5", "0x10",
        "True", "x\t# c", "Ünï", "c\u{a0}d"];
    let pad = " ".repeat(indent);
    let count = 1 + rng.next() % 4;
    let mut used = Vec::new();
    for _ in 0..count {
        let key = rng.pick(&keys);
        if used.contains(&key) {
            continue;
        }
        used.push(key);
        let step = if rng.next() % 2 == 0 { 2 } else { 4 };
        match rng.next() % 6 {
            0 if depth < 3 => {
                out.push_str(&format!("{pad}{key}:\n"));
                render(rng, depth + 1, indent + step, out);
            }
            1 => {
                out.push_str(&format!("{pad}{key}:\n"));
                let at = if rng.next() % 3 == 0 { indent } else { indent + step };
                for _ in 0..1 + rng.next() % 3 {
                    out.push_str(&format!("{}- {}\n", " ".repeat(at), scalar(rng, &scalars)));
                }
            }
            2 => {
                out.push_str(&format!("{pad}{key}: {}\n", rng.pick(&["|", ">", "|-", ">+"])));
                for _ in 0..1 + rng.next() % 3 {
                    out.push_str(&format!("{}{}\n", " ".repeat(indent + step), rng.pick(&["text", "a: b", "- x", "# not a comment"])));
                }
            }
            3 => out.push_str(&format!("{pad}{key}: [a, b-c, {}]\n", scalar(rng, &["1", "2.5", "x y"]))),
            4 => out.push_str(&format!("{pad}{key}:\n")),
            _ => out.push_str(&format!("{pad}{key}: {}\n", scalar(rng, &scalars))),
        }
        if rng.next() % 5 == 0 {
            out.push_str(&format!("{pad}# comment\n"));
        }
    }
}

fn flatten_values(value: &serde_yml::Value, prefix: &str, out: &mut Vec<(String, String)>) {
    match value {
        serde_yml::Value::Mapping(map) => {
            for (key, value) in map {
                let Some(key_str) = key.as_str() else { continue };
                let next = if prefix.is_empty() { key_str.to_string() } else { format!("{prefix}.{key_str}") };
                flatten_values(value, &next, out);
            }
        }
        serde_yml::Value::Sequence(values) => {
            let joined = values.iter().filter_map(yaml_scalar_to_string).collect::<Vec<_>>().join(",");
            out.push((prefix.to_string(), joined));
        }
        _ => {
            if let Some(text) = yaml_scalar_to_string(value) {
                out.push((prefix.to_string(), text));
            }
        }
    }
}

/// br's actor from one file, as actor_from_layer gives it. Err("fails") if br can't read the file, Err("guess") if two
/// keys are `actor` once normal, so that get_startup_value takes the first of a HashMap.
fn br_actor(text: &str) -> Result<Option<String>, &'static str> {
    let value: serde_yml::Value = serde_yml::from_str(text).map_err(|_| "fails")?;
    let mut out = Vec::new();
    flatten_values(&value, "", &mut out);
    let found: Vec<_> = out.into_iter().filter(|(k, _)| k.trim().to_lowercase().replace('_', "-") == "actor").collect();
    match found.len() {
        0 => Ok(None),
        1 => {
            let v = found[0].1.trim();
            Ok(if v.is_empty() { None } else { Some(v.to_string()) })
        }
        _ => Err("guess"),
    }
}

/// The port's actor from the folder's file: the gate (yaml_keys, is_plain_actor), then actor_in, then layer_actor's trim.
/// None if the port refuses.
fn port_actor(text: &str) -> Option<Option<String>> {
    yaml_keys(text.as_bytes())?;
    if !is_plain_actor(text.as_bytes()) {
        return None;
    }
    let value = actor_in(text.as_bytes()).ok()?;
    Some(value.and_then(|v| {
        let v = String::from_utf8(trimmed(&v).to_vec()).unwrap();
        if v.is_empty() { None } else { Some(v) }
    }))
}

/// [both refuse or br fails and the port refuses, agree, port refuses only, danger].
fn compare_actor(text: &str, counts: &mut [u64; 4], shown: &mut usize) {
    let br = br_actor(text);
    let port = port_actor(text);
    match (&br, &port) {
        (_, None) => {
            if br.is_ok() { counts[2] += 1 } else { counts[0] += 1 }
        }
        (Ok(b), Some(p)) if b == p => counts[1] += 1,
        _ => {
            counts[3] += 1;
            if *shown < 15 {
                *shown += 1;
                println!("ACTOR DIFFERS {:?}: br {:?} port {:?}", text, br, port);
            }
        }
    }
}

/// What `br` leaves of a configured prefix (normalize_configured_prefix, src/util/id.rs).
fn left_of_prefix(text: &str) -> String {
    let kept: String = text.chars().filter(|c| c.is_ascii_alphanumeric() || "_-.:#".contains(*c)).take(64).collect();
    kept.trim_end_matches(['_', '-', '.', ':', '#']).to_string()
}

/// [br fails, agree, port refuses only, danger]: whether each prefix in the file is one that `br` can use. Where a file has
/// two, `br` looks at one of them by chance, so one that it can't use counts.
fn compare_prefix(text: &str, counts: &mut [u64; 4], shown: &mut usize) {
    let takes = yaml_keys(text.as_bytes()).is_some() && is_plain_prefix(text.as_bytes());
    let Ok(value) = serde_yml::from_str::<serde_yml::Value>(text) else {
        counts[if takes { 3 } else { 0 }] += 1;
        if takes && *shown < 15 {
            *shown += 1;
            println!("BR FAILS, AND THE PREFIX IS TAKEN {text:?}");
        }
        return;
    };
    let mut out = Vec::new();
    flatten_values(&value, "", &mut out);
    let is_usable = out.iter().all(|(key, value)| {
        let key = key.trim().to_lowercase().replace('_', "-");
        (key != "issue-prefix" && key != "prefix") || !left_of_prefix(value).is_empty()
    });
    match (is_usable, takes) {
        (true, false) => counts[2] += 1,
        (false, true) => {
            counts[3] += 1;
            if *shown < 15 {
                *shown += 1;
                println!("PREFIX DIFFERS {text:?}");
            }
        }
        _ => counts[1] += 1,
    }
}

/// The prefix that `br create` takes from one file, as it leaves it. Err("fails") if br can't read the file, Err("guess") if a key is
/// `prefix`, or if two values differ, since br takes the first of a HashMap then.
fn br_prefix(text: &str) -> Result<Option<String>, &'static str> {
    let value: serde_yml::Value = serde_yml::from_str(text).map_err(|_| "fails")?;
    let mut out = Vec::new();
    flatten_values(&value, "", &mut out);
    let mut found: Option<String> = None;
    for (key, value) in out {
        match key.trim().to_lowercase().replace('_', "-").as_str() {
            "prefix" => return Err("guess"),
            "issue-prefix" if found.as_ref().is_some_and(|old| *old != value) => return Err("guess"),
            "issue-prefix" => found = Some(value),
            _ => {}
        }
    }
    Ok(found.map(|value| left_of_prefix(&value)))
}

/// [br fails or guesses and the port refuses, agree, port refuses only, danger].
fn compare_prefix_value(text: &str, counts: &mut [u64; 4], shown: &mut usize) {
    let is_let_through = yaml_keys(text.as_bytes()).is_some() && is_plain_prefix(text.as_bytes());
    let port = if is_let_through { prefix_in(text.as_bytes()).ok() } else { None };
    let port = port.map(|value| value.map(|value| left_of_prefix(&String::from_utf8(value).unwrap())));
    let br = br_prefix(text);
    match (&br, &port) {
        (_, None) => counts[if br.is_ok() { 2 } else { 0 }] += 1,
        (Ok(b), Some(p)) if b == p => counts[1] += 1,
        _ => {
            counts[3] += 1;
            if *shown < 15 {
                *shown += 1;
                println!("PREFIX'S VALUE DIFFERS {text:?}: br {br:?} port {port:?}");
            }
        }
    }
}

const PREFIXES: [&str; 32] = [
    "a", "--", "\"--\"", "'-'", "\"\"", "''", "~", "null", "NULL", "true", "...", "é", "\"é\"", "é1", "# c", "-- # c", "-a", "a b",
    "[a, b]", "[]", "[--, _]", "{}", "|", ">", "\"\\x2d\"", "\"\\u0041\"", "_", "_-_", "1", "0x1", "(!)", "\"# a\"",
];

/// Files with a prefix: its key in several spellings, a value, perhaps on the lines below, perhaps a second one.
fn prefix_doc(rng: &mut Lcg) -> String {
    let mut text = String::new();
    if rng.next() % 4 == 0 {
        text.push_str(rng.pick(&["actor: x\n", "# c\n", "---\n", "sync:\n  auto_flush: true\n"]));
    }
    for _ in 0..1 + rng.next() % 2 {
        let key = rng.pick(&["issue_prefix", "issue-prefix", "prefix", "Issue_Prefix", "\"prefix\"", "'issue_prefix'", "prefixes", "a"]);
        let mut value = scalar(rng, &PREFIXES);
        if rng.next() % 8 == 0 {
            value = format!("{}{value}", rng.pick(&["_-.:#", "-", "!", " "]).repeat(12 + (rng.next() % 4) as usize));
        }
        match rng.next() % 5 {
            0 => {
                let pad = rng.pick(&["", "  "]);
                text.push_str(&format!("{key}:\n{}{pad}- {value}\n", rng.pick(&["", "\n", "# c\n", "  # c\n"])));
            }
            1 => text.push_str(&format!("{key}:\n  {value}\n")),
            2 => text.push_str(&format!("{key}:\n  {}: {value}\n", rng.pick(&["prefix", "a"]))),
            _ => text.push_str(&format!("{key}: {value}{}", rng.pick(&["\n", "\r\n", "\n  more\n", " # c\n"]))),
        }
    }
    text
}

const ACTOR_VALUES: [&str; 52] = [
    "carol", "carol smith", "\"carol\"", "'carol'", "\"a b\"", "'x y'", "\"\"", "''", "~", "null", "Null", "NULL", "true",
    "True", "TRUE", "false", "yes", "No", "on", "off", "y", "n", "0", "1", "0x10", "0o17", "1e3", "1.0", ".5", "+1", "-1",
    ".inf", ".NaN", "1_000", "2001-12-14", "1:20", "x # c", "x\t# c", "x#c", "c\u{a0}arol", "\u{3000}carol", "carol\u{3000}",
    "=", "a b # c # d", "\"a #b\"", "[a, b]", "{}", "|", "-x", "?x", ":x", "Ünï",
];

/// Files with an actor: `actor:` and a value, perhaps a list or a map below, perhaps other spellings of the key.
fn actor_doc(rng: &mut Lcg) -> String {
    let mut text = String::new();
    if rng.next() % 4 == 0 {
        text.push_str(rng.pick(&["issue_prefix: x\n", "# c\n", "---\n", "sync:\n  auto_flush: true\n"]));
    }
    let key = rng.pick(&["actor", "actor", "actor", "Actor", "\"actor\"", "ACTOR", "actors"]);
    match rng.next() % 5 {
        0 => {
            text.push_str(&format!("{key}:\n"));
            let pad = rng.pick(&["", "  ", "    "]);
            for _ in 0..1 + rng.next() % 3 {
                text.push_str(&format!("{pad}- {}\n", scalar(rng, &ACTOR_VALUES)));
            }
        }
        1 => text.push_str(&format!("{key}:\n  {}: {}\n", rng.pick(&["name", "actor", "x"]), scalar(rng, &ACTOR_VALUES))),
        _ => text.push_str(&format!("{key}: {}\n", scalar(rng, &ACTOR_VALUES))),
    }
    if rng.next() % 3 == 0 {
        text.push_str(rng.pick(&["actor: dan\n", "\"\":\n  actor: eve\n", "db: x\n", "  more\n", "# c\n"]));
    }
    text
}

/// One line of the text changed: its indentation, a sign put in, or the line twice.
fn mutate(rng: &mut Lcg, text: &str) -> String {
    let mut lines: Vec<String> = text.lines().map(str::to_string).collect();
    if lines.is_empty() {
        return text.to_string();
    }
    let at = (rng.next() as usize) % lines.len();
    match rng.next() % 4 {
        0 => lines[at] = format!(" {}", lines[at]),
        1 => {
            if lines[at].starts_with(' ') {
                lines[at].remove(0);
            }
        }
        2 => {
            let signs = [":", "#", "-", "\"", "'", " ", "&", "[", "{", "|", "\t", "\u{85}", "\r", "~"];
            let place = (rng.next() as usize) % (lines[at].len() + 1);
            if lines[at].is_char_boundary(place) {
                lines[at].insert_str(place, rng.pick(&signs));
            }
        }
        _ => {
            let copy = lines[at].clone();
            lines.insert(at, copy);
        }
    }
    lines.join("\n") + "\n"
}

fn compare(text: &str, counts: &mut [u64; 6], shown: &mut usize) {
    let br = br_keys(text);
    let port = yaml_keys(text.as_bytes()).map(|ks| ks.into_iter().map(|k| String::from_utf8(k).unwrap()).collect::<BTreeSet<_>>());
    match (&br, &port) {
        (Err(()), None) => counts[0] += 1,
        (Ok(_), None) => counts[2] += 1,
        (Err(()), Some(_)) => {
            counts[4] += 1;
            if *shown < 12 {
                *shown += 1;
                println!("BR FAILS, PORT READS {:?} -> {:?}", text, port);
            }
        }
        (Ok(b), Some(p)) => {
            let missed: Vec<_> = MATTER.iter().filter(|k| b.contains(**k) && !p.contains(**k)).collect();
            if !missed.is_empty() {
                counts[5] += 1;
                if *shown < 24 {
                    *shown += 1;
                    println!("PORT MISSES {:?} in {:?}: br {:?} port {:?}", missed, text, b, p);
                }
            } else if MATTER.iter().any(|k| p.contains(*k) && !b.contains(*k)) {
                counts[3] += 1;
            } else {
                counts[1] += 1;
            }
        }
    }
}

fn report(name: &str, docs: u64, c: &[u64; 6]) {
    println!(
        "{{\"mode\": \"{name}\", \"docs\": {docs}, \"both_fail\": {}, \"agree\": {}, \"port_refuses_more\": {}, \"port_extra_key\": {}, \
         \"danger_br_fails\": {}, \"danger_missed_key\": {}}}",
        c[0], c[1], c[2], c[3], c[4], c[5]
    );
}

fn main() {
    if std::env::args().nth(1).as_deref() == Some("--files") {
        // Real files, one path a line on standard input: how many does the reader refuse that br reads?
        let mut counts = [0u64; 6];
        let mut shown = 0;
        let mut docs = 0;
        let mut refused = Vec::new();
        // The values, without a word of what they are.
        let (mut actors, mut prefixes, mut silent) = ([0u64; 4], [0u64; 4], usize::MAX);
        for path in std::io::read_to_string(std::io::stdin()).unwrap().lines() {
            let Ok(text) = std::fs::read_to_string(path) else { continue };
            docs += 1;
            let before = counts[2];
            compare(&text, &mut counts, &mut shown);
            if counts[2] != before {
                refused.push(path.to_string());
            }
            compare_actor(&text, &mut actors, &mut silent);
            compare_prefix_value(&text, &mut prefixes, &mut silent);
        }
        report("files", docs, &counts);
        for (mode, counts) in [("actor", actors), ("prefix's value", prefixes)] {
            println!(
                "{{\"mode\": \"files, {mode}\", \"br_fails\": {}, \"agree\": {}, \"port_refuses_more\": {}, \"danger\": {}}}",
                counts[0], counts[1], counts[2], counts[3]
            );
        }
        // The shape of each, with every letter and digit as `a`: no names leave the host.
        for path in refused.iter().take(5) {
            let text = std::fs::read_to_string(path).unwrap_or_default();
            let shape: String = text.chars().map(|c| if c.is_alphanumeric() { 'a' } else { c }).collect();
            println!("REFUSED, BR READS, shape: {:?}", shape);
        }
        return;
    }
    let structured: u64 = std::env::args().nth(2).and_then(|s| s.parse().ok()).unwrap_or(0);
    {
        let mut rng = Lcg(0xfeed);
        let mut counts = [0u64; 6];
        let mut shown = 0;
        for i in 0..structured {
            let mut text = String::new();
            render(&mut rng, 0, 0, &mut text);
            if i % 2 == 1 {
                text = mutate(&mut rng, &text);
            }
            compare(&text, &mut counts, &mut shown);
        }
        if structured > 0 {
            report("structured", structured, &counts);
        }
    }
    {
        // The actor's value, on files made for it and on the structured ones.
        let mut rng = Lcg(0xac70);
        let mut counts = [0u64; 4];
        let mut shown = 0;
        for i in 0..structured {
            let mut text = actor_doc(&mut rng);
            if i % 3 == 1 {
                text = mutate(&mut rng, &text);
            }
            compare_actor(&text, &mut counts, &mut shown);
        }
        let mut rng = Lcg(0xfeed);
        for i in 0..structured {
            let mut text = String::new();
            render(&mut rng, 0, 0, &mut text);
            if i % 2 == 1 {
                text = mutate(&mut rng, &text);
            }
            compare_actor(&text, &mut counts, &mut shown);
        }
        if structured > 0 {
            println!(
                "{{\"mode\": \"actor\", \"docs\": {}, \"refused_both\": {}, \"agree\": {}, \"port_refuses_more\": {}, \"danger\": {}}}",
                2 * structured, counts[0], counts[1], counts[2], counts[3]
            );
        }
    }
    {
        // The prefix of new ids, the same way.
        let mut rng = Lcg(0x9ef1);
        let (mut counts, mut values) = ([0u64; 4], [0u64; 4]);
        let (mut shown, mut told) = (0, 0);
        for i in 0..2 * structured {
            let mut text = String::new();
            if i % 2 == 0 {
                text = prefix_doc(&mut rng);
            } else {
                render(&mut rng, 0, 0, &mut text);
            }
            if i % 3 == 1 {
                text = mutate(&mut rng, &text);
            }
            compare_prefix(&text, &mut counts, &mut shown);
            compare_prefix_value(&text, &mut values, &mut told);
        }
        if structured > 0 {
            for (mode, counts) in [("prefix", counts), ("prefix's value", values)] {
                println!(
                    "{{\"mode\": \"{mode}\", \"docs\": {}, \"br_fails\": {}, \"agree\": {}, \"port_refuses_more\": {}, \"danger\": {}}}",
                    2 * structured, counts[0], counts[1], counts[2], counts[3]
                );
            }
        }
    }
    let count: u64 = std::env::args().nth(1).and_then(|s| s.parse().ok()).unwrap_or(200000);
    let keys = [
        "actor", "Actor", "ACTOR", " actor", "no-db", "no_db", "no.db", "sync", "auto_flush", "auto-import", "history_enabled",
        "db", "\"actor\"", "'no-db'", "a", "b", "x-y", "1", "true", "null", "\"a: b\"", "a#b", "<<", "-x", "lock_timeout",
        "issue_prefix", "inherited_context", "?", "\"\"", "k\u{212a}", "\u{feff}actor", "act\u{85}or", "a\u{2028}b", "x\u{b}y",
    ];
    let values = [
        "", " ", "1", "true", "carol", "\"q\"", "'s'", "\"q", "'s", "[a, b]", "[a", "{a: 1}", "{}", "|", ">", "|-", "&x 1",
        "*x", "!!str 1", "a: b", "- x", "# c", "x # c", "x#c", "~", "null", "'it''s'", "\"a\\\"b\"", "@x", "`x`", "%x", "a:b",
        "? x", "-", "--- x", "x\t# c", "a\rb", "a\u{7f}", "a\u{85}b", "a\u{2029}", "\u{c}x", "\u{fffe}", "x\t",
    ];
    let others = [
        "- item", "-", "-x", "---", "...", "# comment", "", "%YAML 1.2", "? complex", "\ttab: 1", "  text", "   - nested",
        "key", ":", ": x", "--- # doc", "  # indented comment", "\r",
    ];
    let indents = ["", "", "", "  ", "  ", "    ", " ", "\t"];
    let mut rng = Lcg(0x5eed);
    let (mut both_fail, mut agree, mut extra, mut danger_fail, mut danger_miss, mut over_refused) = (0u64, 0u64, 0u64, 0u64, 0u64, 0u64);
    let mut shown = 0;
    for _ in 0..count {
        let lines = 1 + rng.next() % 6;
        let mut text = String::new();
        for _ in 0..lines {
            if rng.next() % 4 == 0 {
                text.push_str(rng.pick(&others));
            } else {
                text.push_str(rng.pick(&indents));
                text.push_str(rng.pick(&keys));
                text.push(':');
                let v = rng.pick(&values);
                if !v.is_empty() {
                    text.push(' ');
                    text.push_str(v);
                }
            }
            text.push('\n');
        }
        let br = br_keys(&text);
        let port = yaml_keys(text.as_bytes())
            .map(|ks| ks.into_iter().map(|k| String::from_utf8(k).unwrap()).collect::<BTreeSet<_>>());
        match (&br, &port) {
            (Err(()), None) => both_fail += 1,
            (Ok(_), None) => over_refused += 1,
            (Err(()), Some(_)) => {
                danger_fail += 1;
                if shown < 12 {
                    shown += 1;
                    println!("BR FAILS, PORT READS {:?} -> {:?}", text, port);
                }
            }
            (Ok(b), Some(p)) => {
                let missed: Vec<_> = MATTER.iter().filter(|k| b.contains(**k) && !p.contains(**k)).collect();
                if !missed.is_empty() {
                    danger_miss += 1;
                    if shown < 24 {
                        shown += 1;
                        println!("PORT MISSES {:?} in {:?}: br {:?} port {:?}", missed, text, b, p);
                    }
                } else if MATTER.iter().any(|k| p.contains(*k) && !b.contains(*k)) {
                    extra += 1;
                } else {
                    agree += 1;
                }
            }
        }
    }
    println!(
        "{{\"docs\": {count}, \"both_fail\": {both_fail}, \"agree\": {agree}, \"port_refuses_more\": {over_refused}, \
         \"port_extra_key\": {extra}, \"danger_br_fails\": {danger_fail}, \"danger_missed_key\": {danger_miss}}}"
    );
}

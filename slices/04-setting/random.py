"""Random trackers, configs, and questions for slice 04: where, info, version, config."""
import importlib.util
import json
import pathlib

spec = importlib.util.spec_from_file_location("random_cases", pathlib.Path(__file__).resolve().parents[2] / "random_cases.py")
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

PREFIXES = ["br", "proj", "my-app", "x_1", "alpha", "z"]
KEYS_KNOWN = [
    "issue_prefix", "issue-prefix", "prefix", "min_hash_length", "max_hash_length",
    "max_collision_prob", "default_priority", "default_type", "display.color",
    "sync.auto_flush", "sync.auto-import", "no_db", "actor", "claim_exclusive",
    "lock_timeout", "external_projects.My-App", "external-projects.app.v1",
]
KEYS_UNKNOWN = ["issue_prefx", "sync.flsh", "unknown.custom", "display.colour", "zzz_foo"]
SET_VALS = [
    "alpha", "true", "false", "null", "0", "42", "-7", "0.25", "hello world",
    "a: b", "a #c", "a:b", "a'b", "yes", "no", "123", "", "  spaced  ",
]


def random_yaml(rng):
    lines = []
    if rng.random() < 0.15:
        lines.append("# random config")
    if rng.random() < 0.6:
        lines.append(f"{rng.choice(['issue_prefix', 'issue-prefix', 'prefix'])}: {rng.choice(PREFIXES)}")
    if rng.random() < 0.4:
        lines.append(f"min_hash_length: {rng.choice([3, 4, 5])}")
    if rng.random() < 0.4:
        lines.append(f"actor: {rng.choice(['alice', 'bob', 'dev-1'])}")
    if rng.random() < 0.35:
        lines.append("display:")
        lines.append(f"  color: {rng.choice(['true', 'false'])}")
    if rng.random() < 0.35:
        lines.append("sync:")
        lines.append(f"  auto_flush: {rng.choice(['true', 'false'])}")
        if rng.random() < 0.5:
            lines.append(f"  auto_import: {rng.choice(['true', 'false'])}")
    if rng.random() < 0.25:
        lines.append("external_projects:")
        lines.append(f"  My-App: ../my-app")
    return "\n".join(lines) + ("\n" if lines else "")


def random_bundle(rng, jsonl_bytes, include_home=True):
    files = {".beads/issues.jsonl": jsonl_bytes.decode("utf-8", "replace")}
    if rng.random() < 0.6:
        files[".beads/config.yaml"] = random_yaml(rng)
    if include_home:
        files["~/keep"] = ""
        if rng.random() < 0.35:
            files["~/.config/beads/config.yaml"] = random_yaml(rng)
        if rng.random() < 0.2:
            files["~/.beads/config.yaml"] = f"actor: {rng.choice(['leg1', 'leg2'])}\n"
    return json.dumps(files).encode("utf-8")


def case(rng, folder):
    _, raw_jsonl = shared.case(rng, folder)
    cmd = rng.choice([
        "where", "where", "version", "info", "info", "info_msg",
        "cfg_path", "cfg_schema", "cfg_list", "cfg_list", "cfg_get", "cfg_get",
        "cfg_set", "cfg_set", "cfg_del",
    ])
    json_flag = ["--json"] * (rng.random() < 0.55)
    quiet_flag = ["-q"] * (rng.random() < 0.1)
    nodb_flag = ["--no-db"] * (rng.random() < 0.5)
    env_words = []
    if rng.random() < 0.2:
        env_words.append(f"@BD_ACTOR={rng.choice(['envbot', 'ci', 'alice'])}")
    if rng.random() < 0.15:
        env_words.append(f"@USER={rng.choice(['u1', 'u2', ''])}")

    if cmd == "version":
        short_flag = ["-s"] * (rng.random() < 0.45)
        return [*short_flag, "version", *json_flag, *quiet_flag] if False else ["version", *short_flag, *json_flag, *quiet_flag], raw_jsonl

    if cmd == "info_msg":
        flag = rng.choice(["--whats-new", "--thanks"])
        return ["info", flag, *json_flag, *quiet_flag], raw_jsonl

    if cmd == "cfg_schema":
        fmt = rng.choice([[], ["--format", "text"], ["--format", "json"]])
        return ["config", "schema", *fmt, *json_flag, *quiet_flag], raw_jsonl

    if cmd == "where":
        data = random_bundle(rng, raw_jsonl)
        return ["@bundle", *env_words, "where", *json_flag, *nodb_flag, *quiet_flag], data

    if cmd == "info":
        data = random_bundle(rng, raw_jsonl)
        flags = [*["--schema"] * (rng.random() < 0.35), *["--projections"] * (rng.random() < 0.35)]
        return ["@bundle", *env_words, "info", "--no-db", *flags, *json_flag, *quiet_flag], data

    if cmd == "cfg_path":
        data = random_bundle(rng, raw_jsonl)
        return ["@bundle", "config", "path", *json_flag, *quiet_flag], data

    if cmd == "cfg_list":
        data = random_bundle(rng, raw_jsonl)
        scope = rng.choice([[], [], ["--project"], ["--user"]])
        extra = ["--actor", "cliact"] * (rng.random() < 0.2) + ["--no-daemon"] * (rng.random() < 0.15)
        return ["@bundle", *env_words, "config", "list", *scope, *extra, *json_flag, *nodb_flag, *quiet_flag], data

    if cmd == "cfg_get":
        data = random_bundle(rng, raw_jsonl)
        key = rng.choice(KEYS_KNOWN + KEYS_UNKNOWN + ["db"])
        return ["@bundle", *env_words, "config", "get", key, *json_flag, *nodb_flag, *quiet_flag], data

    if cmd == "cfg_set":
        data = random_bundle(rng, raw_jsonl)
        key = rng.choice(KEYS_KNOWN + KEYS_UNKNOWN)
        val = rng.choice(PREFIXES if "prefix" in key else SET_VALS)
        args = [f"{key}={val}"] if rng.random() < 0.6 else [key, val]
        return ["@bundle", *env_words, "config", "set", *args, "--no-db", *json_flag, *quiet_flag], data

    # cfg_del
    data = random_bundle(rng, raw_jsonl)
    key = rng.choice(KEYS_KNOWN + KEYS_UNKNOWN)
    sub = rng.choice(["delete", "unset"])
    return ["@bundle", *env_words, "config", sub, key, "--no-db", *json_flag, *quiet_flag], data

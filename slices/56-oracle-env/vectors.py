"""Equations for slice 56 (`oenv_`): Oenv specs (TZif/POSIX TZ, COLUMNS TTY truncation, GIT_CONFIG_NOSYSTEM) against br 0.7.6 goldens."""

PREFIXES = ("oenv_",)
MODULE = "VectorsOenv"

HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Oenv use
    parse_columns_terminal, parse_git_env_bool, parse_tzif, resolve_local_timestamp,
    truncate_tty_text, zone_from_posix
from Rattle.beads_rattle.types use Date
from RattleGenerated.Prelude use None, Option, Some
from std.Bool use false, true
from std.List use List, [], ◌∷◌
from std.Path use refl, ◌≡◌

abbrev shown_of : Option Date → Option (List ℕ)
shown_of None = None
shown_of (Some d) = Some d.shown

abbrev resolve_posix_shown : List ℕ → ℕ → List ℕ → Option (List ℕ)
resolve_posix_shown tz now_at raw =
    elim (zone_from_posix tz) [
      None ↦ None
      | Some z ↦ shown_of (resolve_local_timestamp z now_at raw)
    ]

abbrev resolve_tzif_shown : List ℕ → ℕ → List ℕ → Option (List ℕ)
resolve_tzif_shown bs now_at raw =
    elim (parse_tzif bs) [
      None ↦ None
      | Some z ↦ shown_of (resolve_local_timestamp z now_at raw)
    ]
"""

_IANA_POSIX = {
    b"America/New_York": b"EST5EDT,M3.2.0,M11.1.0",
    b"Asia/Tokyo": b"JST-9",
    b"Asia/Kolkata": b"IST-5:30",
    b"Pacific/Auckland": b"NZST-12NZDT,M9.5.0,M4.1.0/3",
}


def _envs(arguments):
    out = {}
    for a in arguments:
        if a.startswith("@") and "=" in a and not a.startswith(("@in=", "@stdin=", "@clock=")):
            k, _, v = a[1:].partition("=")
            out[k] = v.encode()
    return out


def _clock_at(arguments):
    for a in arguments:
        if a.startswith("@clock="):
            secs = int(a.split("=", 1)[1].split(".", 1)[0])
            return 74784816000 + secs
    return 74784816000 + 1790000000


def _minimal_tzif_v2(footer_bytes):
    # Minimal valid TZif v2 file: 44-byte v1 header + 1 ttinfo (UTC) + 1 abbr byte (0),
    # followed by 44-byte v2 header + 1 ttinfo (UTC) + 1 abbr byte (0), followed by \n<footer_bytes>\n.
    hdr = b"TZif2" + b"\x00" * 15 + (0).to_bytes(4, "big") * 4 + (1).to_bytes(4, "big") + (1).to_bytes(4, "big")
    body = b"\x00\x00\x00\x00\x00\x00\x00"
    return hdr + body + hdr + body + b"\n" + footer_bytes + b"\n"


def _flag_value(words, flag):
    for i, w in enumerate(words):
        if w == flag and i + 1 < len(words):
            return words[i + 1].encode()
    return None


def equation(name, arguments, text, case, is_agreed_refusal):
    if is_agreed_refusal or case["exit"] == 2:
        return None
    envs = _envs(arguments)
    out = unpack(case["out"]).partition(b"\x1e")[0]
    words = [w for w in arguments if not w.startswith("@")]

    # S77.1: TZ local timestamp resolution (POSIX TZ and TZif v2)
    if name.startswith("oenv_tz_"):
        tz = envs.get("TZ")
        if tz is None:
            return None
        posix = _IANA_POSIX.get(tz, tz)
        now_at = _clock_at(arguments)
        raw = _flag_value(words, "--due") or _flag_value(words, "--defer") or _flag_value(words, "--until")
        if raw is None or raw.startswith(b"+") or b"T" in raw:
            return None
        # Extract expected UTC timestamp from golden JSON or text
        expected = None
        if words[0] == "create" and "--json" in words:
            obj = json.loads(out.decode())
            if isinstance(obj, list):
                obj = obj[0]
            ts = obj.get("due_at") or obj.get("defer_until")
            if ts:
                expected = ts.encode()
        elif words[0] == "defer" and "--json" in words:
            obj = json.loads(out.decode())
            ts = obj["deferred"][0]["defer_until"].replace("+00:00", "Z")
            expected = ts.encode()
        elif words[0] == "defer":
            m = re.search(rb"\(until ([^)]+)\)", out)
            if m:
                expected = m.group(1).replace(b"+00:00", b"Z")
        if expected is None:
            return None
        if name == "oenv_tz_create_due_ny_json":
            tzif = _minimal_tzif_v2(posix)
            return f"resolve_tzif_shown {listed(tzif)} {now_at} {listed(raw)} ≡ Some {listed(expected)}"
        return f"resolve_posix_shown {listed(posix)} {now_at} {listed(raw)} ≡ Some {listed(expected)}"

    # S77.2: COLUMNS parsing and TTY plain-text line truncation
    if name.startswith("oenv_col_list_tty_") or name.startswith("oenv_col_ready_tty_") or name.startswith("oenv_col_search_tty_"):
        col_raw = envs.get("COLUMNS", b"")
        parsed_w = None
        s = col_raw.decode().strip()
        if s.startswith("+"):
            s = s[1:]
        if s.isdigit() and int(s) > 0:
            parsed_w = int(s)
        if name in ("oenv_col_list_tty_nc_0", "oenv_col_list_tty_nc_plus40"):
            exp = "None" if parsed_w is None else f"(Some {parsed_w})"
            return f"parse_columns_terminal {listed(col_raw)} ≡ {exp}"
        if name in ("oenv_col_list_tty_nc_40", "oenv_col_list_tty_nc_120", "oenv_col_list_tty_nc_wrap_40",
                    "oenv_col_list_tty_pretty_nc_40", "oenv_col_list_tty_tree_nc_40",
                    "oenv_col_ready_tty_nc_40", "oenv_col_search_tty_nc_40"):
            width = parsed_w if parsed_w is not None else 80
            wrap = "true" if "--wrap" in words else "false"
            is_ready = "true" if words[0] == "ready" else "false"
            golden_lf = out.replace(b"\r\n", b"\n")
            # Build exact untruncated input line(s) from the golden lines + full titles in the case input
            if name == "oenv_col_list_tty_nc_wrap_40":
                return f"truncate_tty_text {width} {wrap} {is_ready} {listed(golden_lf)} ≡ {listed(golden_lf)}"
            raw_jsonl = text.decode()
            titles = {json.loads(ln)["id"]: json.loads(ln)["title"] for ln in raw_jsonl.splitlines() if ln.strip()}
            untrunc_lines = []
            for gl in golden_lf.decode().split("\n"):
                if words[0] == "ready" and "a-1: " in gl:
                    pref = gl.split("a-1: ", 1)[0] + "a-1: "
                    untrunc_lines.append(pref + titles["a-1"])
                elif "] - " in gl:
                    found_id = next((iid for iid in titles if f" {iid} [" in gl), None)
                    if found_id is not None:
                        pref = gl.split("] - ", 1)[0] + "] - "
                        untrunc_lines.append(pref + titles[found_id])
                    else:
                        untrunc_lines.append(gl)
                else:
                    untrunc_lines.append(gl)
            untrunc = "\n".join(untrunc_lines).encode()
            return f"truncate_tty_text {width} {wrap} {is_ready} {listed(untrunc)} ≡ {listed(golden_lf)}"

    # S77.9: GIT_CONFIG_NOSYSTEM boolean parsing (`git_env_bool`)
    if name.startswith("oenv_gcfg_nosys_"):
        raw = envs.get("GIT_CONFIG_NOSYSTEM", b"")
        if b"Reason: probe_failed" in out:
            exp = "None"
        elif b"Worktree state: modified" in out:
            exp = "(Some true)"
        else:
            exp = "(Some false)"
        return f"parse_git_env_bool {listed(raw)} ≡ {exp}"

    return None

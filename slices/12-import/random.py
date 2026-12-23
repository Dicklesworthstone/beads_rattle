"""Random trackers, and the questions of slice 12 (`sync --import-only`, `--reconcile --dry-run`, `--flush-only --force`)."""
import importlib.util
import pathlib

spec = importlib.util.spec_from_file_location("random_cases", pathlib.Path(__file__).resolve().parents[2] / "random_cases.py")
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

POLICIES = ["strict", "best-effort", "best_effort", "best", "partial", "required-core", "required_core", "core", "STRICT", "bogus"]
ORPHANS = ["strict", "resurrect", "skip", "allow", "STRICT", "nope"]


def case(rng, folder):
    _, data = shared.case(rng, folder)
    pick = rng.random()
    if pick < 0.40:
        # `sync --import-only --no-db` with combinations of --json/--robot, -q, --force, --rebuild, --orphans.
        args = ["sync", "--import-only", "--no-db"]
        if rng.random() < 0.5:
            args.append("--json" if rng.random() < 0.8 else "--robot")
        if rng.random() < 0.15:
            args.append("-q")
        if rng.random() < 0.5:
            args.append("--force")
        if rng.random() < 0.2:
            args.append("--rebuild")
        if rng.random() < 0.25:
            args += ["--orphans", rng.choice(ORPHANS)]
        return args, data
    if pick < 0.75:
        # `sync --reconcile --dry-run` (with `--no-db` or alone without a DB; text or `-q`).
        args = ["sync", "--reconcile", "--dry-run"]
        if rng.random() < 0.5:
            args.append("--no-db")
        if rng.random() < 0.15:
            args.append("-q")
        return args, data
    # `sync --flush-only --force --no-db` with optional --json/--robot, -q, --error-policy.
    args = ["sync", "--flush-only", "--force", "--no-db"]
    if rng.random() < 0.5:
        args.append("--json" if rng.random() < 0.8 else "--robot")
    if rng.random() < 0.15:
        args.append("-q")
    if rng.random() < 0.35:
        args += ["--error-policy", rng.choice(POLICIES)]
    return args, data

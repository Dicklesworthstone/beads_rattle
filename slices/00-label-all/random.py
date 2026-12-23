"""Random trackers, and the question of this slice."""
import importlib.util
import pathlib

spec = importlib.util.spec_from_file_location("random_cases", pathlib.Path(__file__).resolve().parents[2] / "random_cases.py")
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)


def case(rng, folder):
    _, data = shared.case(rng, folder)
    return ["label", "list-all", *["--json"] * (rng.random() < 0.6), *["--no-db"] * (rng.random() < 0.3), *["-q"] * (rng.random() < 0.05)], data

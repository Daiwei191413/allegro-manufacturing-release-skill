import importlib.util
from pathlib import Path
import tempfile
import unittest


MODULE_PATH = Path(__file__).parents[1] / "scripts" / "release_gate.py"
SPEC = importlib.util.spec_from_file_location("release_gate", MODULE_PATH)
release_gate = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(release_gate)


class ReleaseGateTests(unittest.TestCase):
    def create_files(self, root: Path):
        for name in ("source/board.brd", "fab/top.art", "fab/drill.drl"):
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(name, encoding="utf-8")

    def plan(self):
        return {
            "schema": 1,
            "candidate_id": "BOARD-A-C01",
            "groups": {
                "source": ["source/board.brd"],
                "artwork": ["fab/top.art"],
                "drill": ["fab/drill.drl"],
            },
        }

    def test_valid_plan_creates_manifest(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.create_files(root)
            issues, manifest = release_gate.audit(root, self.plan())
            self.assertEqual(issues, [])
            self.assertEqual(len(manifest["files"]), 3)

    def test_missing_file_is_an_issue(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.create_files(root)
            (root / "fab/drill.drl").unlink()
            issues, _ = release_gate.audit(root, self.plan())
            self.assertEqual(issues, ["MISSING: fab/drill.drl"])

    def test_rejects_multiple_source_boards(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            plan = self.plan()
            plan["groups"]["source"].append("source/other.brd")
            with self.assertRaisesRegex(ValueError, "exactly one"):
                release_gate.audit(root, plan)


if __name__ == "__main__":
    unittest.main()


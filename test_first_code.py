import importlib.util
import os
import re
import shutil
import subprocess
import tempfile
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))


def circular_mean_of(kit):
    path = os.path.join(kit, "code", "series.py")
    spec = importlib.util.spec_from_file_location("series_of_a_kit", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.circular_mean


def commands_that_use_the_first_code():
    with open(os.path.join(ROOT, "RESULT.md")) as f:
        blocks = re.findall(r"^```\n(.*?)^```$", f.read(), re.MULTILINE | re.DOTALL)
    return [block for block in blocks if "first-code" in block]


class TestFirstCode(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name

    def test_only_the_first_code_gives_360(self):
        for name in ("code", "errors"):
            shutil.copytree(os.path.join(ROOT, name), os.path.join(self.folder, name))
        self.assertEqual(circular_mean_of(self.folder)([350, 10]), 0.0)
        subprocess.run(["patch", "-s", "-p1", "-d", self.folder, "-i",
                        os.path.join(ROOT, "first-code.patch")], check=True)
        shutil.rmtree(os.path.join(self.folder, "code", "__pycache__"), ignore_errors=True)
        self.assertEqual(circular_mean_of(self.folder)([350, 10]), 360.0)

    def test_the_commands_of_the_result_give_the_saved_scores_of_haiku_1(self):
        blocks = commands_that_use_the_first_code()
        self.assertEqual(len(blocks), 1)
        self.assertEqual(blocks[0].count("| diff - scores/haiku-1-first-code-"), 2)
        done = subprocess.run(["sh", "-e", "-c", blocks[0]], cwd=ROOT,
                              env=dict(os.environ, TMPDIR=self.folder),
                              capture_output=True, text=True)
        self.assertEqual((done.returncode, done.stdout), (0, ""), done.stderr)


if __name__ == "__main__":
    unittest.main()

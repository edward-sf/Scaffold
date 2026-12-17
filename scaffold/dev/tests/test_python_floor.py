import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FLOOR = "python3.11"        # the oldest Python the READMEs promise; its syntax is the limit for the code
ROOTS = ("plugin/scripts", "scaffold/firstsession")
ENTRY_SCRIPTS = ("plugin/scripts/scaffold-check", "scaffold/first-session", "scaffold/dev/rehearse",
                 "scaffold/dev/rehearse-leg",
                 "scaffold/dev/fakegh/gh")
CHECKER = ("import sys\n"
           "bad = 0\n"
           "for path in sys.argv[1:]:\n"
           "    try:\n"
           "        compile(open(path, encoding='utf-8').read(), path, 'exec')\n"
           "    except SyntaxError as e:\n"
           "        bad += 1; print(f'{path}:{e.lineno}: {e.msg}')\n"
           "sys.exit(1 if bad else 0)\n")


def sources() -> list[Path]:
    found = [p for r in ROOTS for p in sorted((ROOT / r).rglob("*.py"))]
    return found + [ROOT / s for s in ENTRY_SCRIPTS]


class PythonFloor(unittest.TestCase):
    def test_no_entry_script_is_missing_from_the_list(self):
        for folder in ("plugin/scripts", "scaffold/dev", "scaffold/dev/fakegh"):
            for path in sorted((ROOT / folder).iterdir()):
                if path.is_file() and path.suffix != ".py":
                    try:
                        first = path.read_text(encoding="utf-8").splitlines()[:1]
                    except (UnicodeDecodeError, OSError):
                        continue
                    if first and first[0].startswith("#!") and "python" in first[0]:
                        self.assertIn(str(path.relative_to(ROOT)), ENTRY_SCRIPTS,
                                      f"{path.relative_to(ROOT)} starts with a Python shebang; add it to ENTRY_SCRIPTS")

    def test_the_entry_scripts_are_python(self):
        for s in ENTRY_SCRIPTS:
            self.assertTrue((ROOT / s).read_text().startswith("#!") and "python" in (ROOT / s).read_text().splitlines()[0], s)

    def test_every_python_source_parses_on_the_oldest_supported_python(self):
        python = shutil.which(FLOOR)
        if python is None:
            self.skipTest(f"{FLOOR}, the oldest supported Python, is not installed here, so the syntax of the "
                          "sources was not checked against it")
        done = subprocess.run([python, "-B", "-c", CHECKER, *map(str, sources())], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, f"these files do not parse on {FLOOR}:\n{done.stdout}{done.stderr}")


if __name__ == "__main__":
    unittest.main()

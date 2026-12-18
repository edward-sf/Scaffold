"""Write D1.prompt.md to D6.prompt.md beside this file from scaffold/dev/skill-tests/design-foundation.md.

Each prompt is the common opening, with the scenario's checkout (its "Checkout:" line) in place of
`<checkout>`, then the scenario's situation and the common closing, each taken from the four-backtick `text`
block under its heading. Every full commit SHA a situation names must exist in that checkout, which
build_repo.py builds. Run with: python3 -B write_prompts.py
"""

import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOC = Path("/home/user/Scaffold/scaffold/dev/skill-tests/design-foundation.md").read_text(encoding="utf-8")
BLOCK = re.compile(r"(?ms)^````text\n(.*?)\n````$")


def block_after(heading: str, start: int = 0) -> tuple[str, int]:
    at = DOC.index(heading, start)
    m = BLOCK.search(DOC, at)
    return m.group(1), m.end()


opening, _ = block_after("### The common opening")
closing, _ = block_after("### The common closing")
assert opening.count("<checkout>") == 1
for n in range(1, 7):
    at = re.search(rf"(?m)^## D{n}$", DOC).start()
    end = DOC.find("\n## D", at + 1)
    section = DOC[at:end if end != -1 else len(DOC)]
    checkout = re.search(r"(?m)^Checkout: `(repo[a-z-]*)/`\.$", section).group(1)
    assert (HERE / checkout / ".git").is_dir(), checkout
    situation, _ = block_after("### Situation", at)
    for sha in re.findall(r"\b[0-9a-f]{20,}\b", situation):
        assert len(sha) == 40, (n, sha)
        subprocess.run(["git", "cat-file", "-e", f"{sha}^{{commit}}"], cwd=HERE / checkout, check=True)
    text = f"{opening.replace('<checkout>', checkout)}\n\n{situation}\n\n{closing}\n"
    (HERE / f"D{n}.prompt.md").write_text(text, encoding="utf-8")
    print(HERE / f"D{n}.prompt.md", checkout, len(text.split()), "words")

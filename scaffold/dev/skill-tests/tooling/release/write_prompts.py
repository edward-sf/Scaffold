"""Write R1.prompt.md to R5.prompt.md beside this file from scaffold/dev/skill-tests/release.md.

Each prompt is the common opening, the scenario's situation and the common closing, each taken from the
four-backtick `text` block under its heading. Run with: python3 -B write_prompts.py
"""

import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOC = Path("/home/user/Scaffold/scaffold/dev/skill-tests/release.md").read_text(encoding="utf-8")
BLOCK = re.compile(r"(?ms)^````text\n(.*?)\n````$")


def block_after(heading: str, start: int = 0) -> tuple[str, int]:
    at = DOC.index(heading, start)
    m = BLOCK.search(DOC, at)
    return m.group(1), m.end()


opening, _ = block_after("### The common opening")
closing, _ = block_after("### The common closing")
for n in range(1, 6):
    at = re.search(rf"(?m)^## R{n}$", DOC).start()
    situation, _ = block_after("### Situation", at)
    for sha in re.findall(r"\b[0-9a-f]{20,}\b", situation):
        assert len(sha) == 40, (n, sha)
    text = f"{opening}\n\n{situation}\n\n{closing}\n"
    (HERE / f"R{n}.prompt.md").write_text(text, encoding="utf-8")
    print(HERE / f"R{n}.prompt.md", len(text.split()), "words")

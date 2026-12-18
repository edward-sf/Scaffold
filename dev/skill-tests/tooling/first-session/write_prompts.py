"""Write S1.prompt.md to S6.prompt.md beside this file from dev/skill-tests/first-session.md.

Each prompt is the common opening, with the scenario's checkout (its "Checkout:" line) in place of `<checkout>`,
then the scenario's situation and the common closing, each taken from the four-backtick `text` block under its
heading. build_repos.py builds the checkouts and saves what the tool printed in each s<n>/quoted/; every full
commit SHA a situation names must exist in its checkout, and every saved output of the scenario must appear in its
situation, indented by four spaces, as the tool printed it. Run with: python3 -B write_prompts.py
"""

import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOC = Path("/home/user/Scaffold/dev/skill-tests/first-session.md").read_text(encoding="utf-8")
BLOCK = re.compile(r"(?ms)^````text\n(.*?)\n````$")


def block_after(heading: str, start: int = 0) -> str:
    at = DOC.index(heading, start)
    return BLOCK.search(DOC, at).group(1)


def indented(text: str) -> str:
    return "\n".join(f"    {line}" if line else "" for line in text.rstrip("\n").splitlines())


opening = block_after("### The common opening")
closing = block_after("### The common closing")
assert opening.count("<checkout>") == 1
(HERE / "results").mkdir(exist_ok=True)
for n in range(1, 7):
    at = re.search(rf"(?m)^## S{n}$", DOC).start()
    end = DOC.find("\n## S", at + 1)
    section = DOC[at:end if end != -1 else len(DOC)]
    checkout = re.search(r"(?m)^Checkout: `(s[1-6]/repo)/`\.$", section).group(1)
    assert checkout == f"s{n}/repo", (n, checkout)
    assert (HERE / checkout / ".git").is_dir(), checkout
    situation = block_after("### Situation", at)
    for sha in re.findall(r"\b[0-9a-f]{20,}\b", situation):
        assert len(sha) == 40, (n, sha)
        subprocess.run(["git", "cat-file", "-e", f"{sha}^{{commit}}"], cwd=HERE / checkout, check=True)
    for saved in sorted((HERE / f"s{n}/quoted").glob("*.txt")):
        assert indented(saved.read_text(encoding="utf-8")) in situation, (n, saved.name)
    text = f"{opening.replace('<checkout>', checkout)}\n\n{situation}\n\n{closing}\n"
    (HERE / f"S{n}.prompt.md").write_text(text, encoding="utf-8")
    print(HERE / f"S{n}.prompt.md", checkout, len(text.split()), "words")

# Scenario tooling

The scripts that built the scratch repositories and the prompt files for the scenarios in `../leg.md`, `../release.md`, `../design-foundation.md` and `../first-session.md`. They are kept so that a scenario can be run again as it was first run.

- `leg/build_repo.py` builds the repository the leg and release scenarios stand in: the fixture product partway through a leg, with the documents of a conventions-2 repository as the first-session tool renders them.
- `design/build_repo.py` builds the three repositories the design-foundation scenarios stand in.
- `first-session/build_repos.py` builds the six repositories the first-session scenarios stand in, each taken through the first session's stages by the plugin's own `scaffold-first-session` against the fake GitHub, and saves what the tool printed that a scenario quotes.
- `*/write_prompts.py` writes one prompt file per scenario from the scenario file, which is the single source for each prompt.

They were written for one session's machine, so three things need changing before they run elsewhere:

1. **They write their output beside themselves.** Copy the four folders to a scratch directory first, side by side and under these names: `leg/` as `leg-scenarios/`, `release/` as `release-scenarios/`, `design/` as `design-scenarios/`, `first-session/` as `first-session-scenarios/`. The design script loads the leg script from `../leg-scenarios/`. Nothing they write belongs in the repository.
2. **Each script holds this checkout's absolute path,** `/home/user/Scaffold`, near its top. Change it to yours.
3. **Each scenario file names the scratch repository's path** in the opening that every prompt shares; that session's was under `/tmp/claude-0/`. Change it there to where you built the repository, then write the prompts again.

Run the scripts with `python3 -B`. How a scenario is run is described at the top of each scenario file.

Two more things a later run will meet:

- **A rebuilt repository has a new first commit.** `leg/build_repo.py` now writes the newer sentence on who may merge into the scratch repository's first commit, so after a rebuild that commit's SHA differs from `73d0fbc8b10a1bc4ac14cae7da8fc338bae22cde`, which the situations in `../release.md` cite as `main`'s head before the merge and as the commit of `v0.2.0`. Replace it there with the new SHA wherever it appears, then write the prompts again.
- **A scenario agent writes its result with its file tool.** When a run's answer is to be saved to a file, tell the agent, beside its prompt, to write it with its file-writing tool, never through a shell command. In one run an agent wrote its answer through a heredoc that broke, and the shell ran part of the answer as commands in this repository's checkout.

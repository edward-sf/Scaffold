# Scenario tooling

The scripts that built the scratch repositories and the prompt files for the scenarios in `../leg.md`, `../release.md` and `../design-foundation.md`. They are kept so that a scenario can be run again as it was first run.

- `leg/build_repo.py` builds the repository the leg and release scenarios stand in: the fixture product partway through a leg, with the documents of a conventions-2 repository as the first-session tool renders them.
- `design/build_repo.py` builds the three repositories the design-foundation scenarios stand in.
- `*/write_prompts.py` writes one prompt file per scenario from the scenario file, which is the single source for each prompt.

They were written for one session's machine, so three things need changing before they run elsewhere:

1. **They write their output beside themselves.** Copy the three folders to a scratch directory first, side by side and under these names: `leg/` as `leg-scenarios/`, `release/` as `release-scenarios/`, `design/` as `design-scenarios/`. The design script loads the leg script from `../leg-scenarios/`. Nothing they write belongs in the repository.
2. **Each script holds this checkout's absolute path,** `/home/user/Scaffold`, near its top. Change it to yours.
3. **Each scenario file names the scratch repository's path** in the opening that every prompt shares; that session's was under `/tmp/claude-0/`. Change it there to where you built the repository, then write the prompts again.

Run the scripts with `python3 -B`. How a scenario is run is described at the top of each scenario file.

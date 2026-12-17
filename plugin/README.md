# scaffold plugin

A Claude Code plugin for repositories made from the Scaffold template. It carries the skills that run a release and set the design foundation, and a script that checks a release against GitHub.

It works with workflow conventions version 2: the repository's `AGENTS.md` holds the line `Workflow conventions: Scaffold 2`.

## Skills

None of these is available yet. They arrive in later releases of the plugin.

- `scaffold:leg`: run one leg of a release.
- `scaffold:release`: the steps after the owner's merge.
- `scaffold:design-foundation`: set the design foundation.

## Other plugins it needs

| Plugin | Marketplace |
| --- | --- |
| `superpowers` | `superpowers-marketplace` (`obra/superpowers-marketplace`) |
| `ponytail` | `ponytail` (`DietrichGebert/ponytail`) |
| `impeccable` | `impeccable` (`pbakaus/impeccable`) |

Claude Code installs them with this plugin. The `scaffold` marketplace lists those three marketplaces as allowed, so the install does not stop to ask. If you install one of them yourself first, it must be enabled at the same scope.

## Install for local sessions

In a Claude Code session:

```
/plugin marketplace add <owner>/<this-repository>
/plugin install scaffold@scaffold
```

Replace `<owner>/<this-repository>` with the GitHub repository that serves the marketplace. Then run `/reload-plugins`, or start a new session.

To try the plugin from a clone without installing it, start Claude Code with `claude --plugin-dir ./plugin --plugin-dir <path to each dependency>`.

## Turn on for cloud sessions

Cloud sessions load the plugins turned on for your Claude account. Turn on `scaffold`, `superpowers`, `ponytail` and `impeccable` there. A synced copy of `scaffold` counts a dependency as met only if it is enabled on the account or installed from its own marketplace.

Cloud sessions do not add the marketplaces a repository lists in `.claude/settings.json`, so a repository setting does not install the plugin there.

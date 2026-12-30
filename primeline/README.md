# primeLine

primeLine is the fork of Prime Agent (upstream: PrimeIntellect-ai/prime-agent) of Stephen Shafer.
This folder holds the parts of the fork that upstream does not have: the tools, the change log, and the feature records.
Files outside `primeline/` are upstream files. Change them only in a feature, so that each upstream merge stays small.

## Location

| Part | Path |
|---|---|
| Repository | `~/work/primeLine` in WSL (`\\wsl.localhost\Ubuntu-26.04\home\buddy\work\primeLine` from Windows) |
| GitHub | `stepheneshafer/primeLine` (remote `origin`). Remote `upstream` is PrimeIntellect-ai/prime-agent. |
| Installed build | `~/.local/share/primeline` |
| Launcher | `~/.local/bin/pl`, a link to `primeline/tools/pl` |
| Update tool | `~/.primeline/bin/pl-update`, a link to `primeline/tools/pl-update` |
| Sessions, kernel venv | `~/.primeline/` |

The repository lives on the Linux disk, because the Rust build of the Linux target is much faster there than on `/mnt/c`.

## Branches

- `primeline`: the product branch. It holds the latest upstream stable tag plus the own commits of primeLine. `pl update` builds and installs this branch.
- `feat/<slug>`: 1 branch for each feature, from `primeline`.
- `main`: the copy of upstream `main` in the fork. Do not commit on it.

## Upstream updates

`pl update` fetches the upstream tags and merges the latest stable tag (vX.Y.Z) into `primeline` with a merge commit.
If the merge has conflicts, it stops. Resolve them, commit, and run `pl update` again.

## Feature steps

A feature can go through SLTF (`.sltf/`, applied on 2026-12-30). Then SLTF makes the branch `sltf/<id>` and runs the nodes, and the feature record names the SLTF request. The steps below are the manual way.

1. `git switch -c feat/<slug> primeline`.
2. Write the feature record `primeline/features/<slug>.md`: the request in Stephen's words, the change, and the test.
3. Change the code. Run the tests of each changed crate in a memory-capped scope:
   `systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=1G cargo test -p <crate> -j 2`
4. Merge: `git switch primeline && git merge --no-ff feat/<slug>`. Add 1 line to `primeline/CHANGELOG.md`.
5. Install: `pl update --force`. Then `pl shutdown --force` restarts the daemon with the new build.
6. Push to `origin` only on Stephen's word.

## Versions

The build keeps the upstream version in `Cargo.toml`. A build with own commits is stamped with the commit (continuous version), so `pl --version` shows the exact commit.

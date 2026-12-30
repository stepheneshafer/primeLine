# primeLine change log

1 line for each change of the fork, newest first: the date, the feature record, and the change.

- 2026-12-30: SLTF runs through `primeline/tools/sltf-run` (clean environment, shared cargo target, 2 jobs). The SLTF suite skips `acp_prompt_holds_open_for_an_awaited_bash_snapshot` (fails on upstream v0.10.10 in this WSL setup; open upstream issue) and uses `--no-fail-fast`. Stephen: "yes enable policy changes".
- 2026-12-30: merge of upstream v0.10.10 (b451b6345), build 0.10.10-continuous installed. `pl-update` fetches tags with `--force`.
- 2026-12-30: own development line starts on upstream v0.10.8. Tools `pl` and `pl-update` are in `primeline/tools/`, and `pl update` merges upstream tags.

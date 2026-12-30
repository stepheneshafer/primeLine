# Feature: inline_mcq

Request (Stephen's words): "now initialize a new primeline feature that will use sltf to develop it: inline_mcq"

Branch: `sltf/inline_mcq` (SLTF makes it from `primeline` at `sltf run`). Worktree: `~/work/primeLine.sltf-wt/inline_mcq`.
SLTF request record: `.sltf/requests/inline_mcq.md` (local, not in git). Kind feature, importance medium, undo easy.

## Change

Stephen answered the meaning and scope in owner-questions-13 (261230, worktree `pl_inlineMCQ`): Q1 A, Q2 A, Q3 B with a note, Q4 A with a note, Q5 a note only, all defaults approved.
The agent at depth 0 asks the user 1 to 5 multiple-choice questions in 1 inline form in the chat view, after the model of the Claude Code tool AskUserQuestion.
The requirements of the request record:

- `await ask.question(questions)` in the Python REPL, a new skill `ask`: 1 to 5 questions, each with a text, a header of at most 12 characters, 2 to 4 options, a flag `multi_select`, and an optional recommended option.
- 1 inline form for all questions: arrow keys or option number, Space toggles in multi-select, 1 Enter submits the form. The recommended option shows in bold.
- Each question has an "Other" row for a free-text answer, and each answer can carry a note.
- The call returns the chosen labels, the Other text, and the note for each question. Esc returns "cancelled". No timeout.
- The call is async and does not hold the kernel: the agent can work on the recommended options while the user answers.
- Subagents cannot use the tool. In a subagent or in headless `-p` mode, the call fails at once.
- The questions and the answers stay in the session transcript.

Stephen confirms the request record in a terminal: `sltf request confirm inline_mcq`.

## Test

Suite of record: the policy key `test_command_default` in `.sltf/policy.json` (`cargo test --workspace` in a 4G memory cap, with the shared target folder).
The spec writer of SLTF sets the user paths.

## Result

Not started.

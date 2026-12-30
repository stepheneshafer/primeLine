# Feature: inline_mcq

Request (Stephen's words): "now initialize a new primeline feature that will use sltf to develop it: inline_mcq"

Branch: `sltf/inline_mcq` (SLTF makes it from `primeline` at `sltf run`). Worktree: `~/work/primeLine.sltf-wt/inline_mcq`.
SLTF request record: `.sltf/requests/inline_mcq.md` (local, not in git). Kind feature, importance medium, undo easy.

## Change

Inference from the name: the agent asks the user multiple-choice questions inline in the primeLine TUI, the user answers with the keyboard, and the answer returns to the agent.
The requirements of the request record:

- An agent can ask the user 1 multiple-choice question from the Python REPL, with a question text and 2 or more options, and the call waits for the answer and returns the chosen option.
- The TUI shows the question and its options inline in the chat view. The user picks with the arrow keys or the option number and submits with Enter. The user can add a free-text note to the answer.
- A question can allow 1 option or more than 1 option.
- With no TUI (headless -p mode or a subagent with no user), the call returns an error at once and does not wait.
- The question and the answer stay in the session transcript, so a resumed session shows them.

Stephen corrects the request record, then confirms it in a terminal: `sltf request confirm inline_mcq`.

## Test

Suite of record: the policy key `test_command_default` in `.sltf/policy.json` (`cargo test --workspace` in a 4G memory cap, with the shared target folder).
The spec writer of SLTF sets the user paths.

## Result

Not started.

---
name: start-clickup-task
description: Start work on a ClickUp task through the ClickUp MCP. Reads the whole task (description, checklists, comments, attachments, linked and parent tasks), flags open points before any code is written, moves the task to in progress and assigns it, creates a git branch named with the task id so ClickUp links the branch, commits and PR, then writes a short plan and waits for a go. Use this whenever the user asks to start, pick up, begin, take or work on a ClickUp task, card or ticket, to "move it to in progress", or pastes a ClickUp task id or link and wants to get going, in English or Portuguese ("começa a task", "pega esse card", "inicia a task", "coloca em andamento"), even if they don't say "ClickUp". Closing a finished task is close-clickup-task.
---

# Start a ClickUp task

By the time code is written, the task should be understood, marked as the user's, and on a branch ClickUp can link back to. Use the ClickUp MCP tools (`clickup_*`, load them with tool search if deferred). If the ClickUp connector isn't connected, say it needs authorizing (`/mcp`) and stop; don't call the ClickUp API another way.

## 1. Read the whole task

- **Task**: the user's id, custom id (`DEV-123`) or URL. If they gave only a name, `clickup_search` for it and ask them to pick when there are several matches.
- `clickup_get_task` with `include: ["description", "checklists", "attachments", "linked_tasks", "dependencies", "subtasks", "custom_fields"]` and `expand_statuses: true`.
- `clickup_get_task_comments`: comments often hold decisions that never reached the description, and a later comment overrides the description.
- The parent task if there is one, and linked or blocking tasks when they define a contract (for example the `[API]` task of a `[Mobile]` one).
- Attachments: download only those the work needs (screenshots of the bug, a spec PDF).

## 2. Check it is ready

List anything a developer would have to ask about:

- `[A CONFIRMAR]` / `[TO CONFIRM]` markers, missing acceptance criteria, an unclear expected behavior for a bug.
- Contradictions between the description and the comments.
- A dependency still open (a waiting-on task not done, an API not shipped).

If something blocks the work, show it and ask before going further, because code written against a guess gets redone. Minor gaps go in the plan as assumptions instead.

## 3. Move to in progress and assign

Do this right away; asking to start the task is the go-ahead.

Pick the status from `available_statuses`, in this order:

1. A status named `in progress` or a close variant (`em andamento`, `em progresso`, `doing`, `fazendo`, `in development`, `desenvolvimento`), any case.
2. Otherwise the first status of type `custom` that comes after the open ones.

If none fits, ask. If the task is already in that status or a later one (review, QA, done), leave it and say so; never move a task backwards.

`clickup_update_task` with `status`, and `assignees: ["me"]` only when the task has no assignee. If someone else is assigned, keep them and ask whether to add the user too.

## 4. Create the branch

- Check the working tree first (`git status`). If there are uncommitted changes, stop and ask; they would ride along onto the new branch.
- If the user asked to work in the current checkout without a branch, skip this step.
- `git fetch origin`, then `git switch -c <branch> origin/<default branch>`.
- Name: `<type>/<task id>-<short-slug>`, where `type` is only ever `feat` or `fix`:
  - `fix` when the task is a bug: something that worked, or should work by an existing rule, now behaves wrong (an error, wrong data, a crash, a regression). Signs: the ClickUp task type is Bug, a "bug"/"erro"/"defeito" tag, or the description shows actual vs expected behavior.
  - `feat` for everything else: new behavior, a change to how something works on purpose, a new report, field or screen, chores and refactors included.
  - Decide from what the task asks, not just its type or tags, since those are often wrong ("Bug: add export button" is a `feat`). If it's truly unclear, ask.
- Use the custom id when the task has one (`feat/DEV-123-export-csv`), otherwise `CU-<id>` (`fix/CU-86a1b2c3-login-timeout`). ClickUp's GitHub integration links any branch, commit or PR whose name contains that id, and close-clickup-task finds the task from it later.

## 5. Plan, then wait

Write a short plan for the user:

- What will change, in behavior terms, mapped to the task's acceptance criteria.
- Files or areas to touch, the project rules that apply (`.ai/rules/index.md` when the repo has it) and any project skill that fits the work (for example a migration or parity skill).
- Tests to add.
- Assumptions taken for the minor gaps from step 2.

End with the task as a markdown link (`[Task name](https://app.clickup.com/t/<id>)`), its new status, and the branch name, then wait for the user's go before writing code.

## 6. When the PR is opened

Any pull request for this task must have the ClickUp task link in its body, so reviewers can read what was asked without searching ClickUp. Put it on its own line near the top, as `ClickUp: [Task name](https://app.clickup.com/t/<id>)` (use the URL from `clickup_get_task`). This holds whoever writes the PR body and whatever template the repo uses; if a PR for the task already exists without the link, add it with `gh pr edit`.

---
name: close-clickup-task
description: Close a ClickUp task after the work is done, through the ClickUp MCP. Writes a short comment saying what was implemented, with the pull request or commit link, shows it for an OK, then posts it and moves the task to its done status. Use this whenever the user asks to close, finish, complete, wrap up or mark done a ClickUp task, card or ticket, to "move it to done", to "comment the PR on the task", or to update ClickUp after a PR or commit, in English or Portuguese ("fecha a task", "finaliza o card", "marca como concluído no ClickUp", "coloca o link do PR na task"), even if they don't say "ClickUp" but give a ClickUp task id or link.
---

# Close a ClickUp task

Three things must happen, all through the ClickUp MCP tools (`clickup_*`, load them with tool search if deferred):

1. A comment on the task saying what was implemented.
2. The PR or commit link in that comment.
3. The task status set to its done status.

The comment is outward-facing, so draft it, show it, and post nothing until the user says OK.

## 1. Find the task and the link

- **Task**: the user's id, custom id (`DEV-123`) or URL. If none was given, look for one in the branch name, PR title/body or commit messages (`gh pr view --json title,body`, `git log`). If still nothing, `clickup_search` with keywords from the PR, then ask the user to pick. Never guess between several matches.
- **Link**: the PR URL or commit URL the user gave. Otherwise:
  - PR for the current branch: `gh pr view --json url,title,body,state,mergedAt`.
  - Commit: `https://github.com/<owner>/<repo>/commit/<full sha>`, with the repo URL from `gh repo view --json url`. Check the commit is pushed (`git branch -r --contains <sha>`); an unpushed commit link is a 404 for everyone else, so tell the user instead of posting it.
  - Several PRs or commits belong to the task: link all of them.
- **Task data**: `clickup_get_task` with `include: ["description", "git_links"]` and `expand_statuses: true`. The description says what was asked; `available_statuses` gives the valid done status.

## 2. Work out what was implemented

Read the real change, not just its title: the PR body and changed files (`gh pr view`, `gh pr diff --name-only`), or `git show --stat <sha>` and the commit message. Compare it with the task description or acceptance criteria and note anything asked for that the change doesn't cover. That gap goes in the comment and in your message to the user, because closing a task that is only half done hides work.

## 3. Pick the done status

From `available_statuses`, in this order:

1. A status named `done` or its translation (`concluído`, `concluida`, `feito`, `finalizado`), any case.
2. Otherwise the status whose type is `done`.
3. Otherwise the status whose type is `closed`.

If none fits, or two fit equally, ask the user. If the task is already in that status, say so; the comment can still be posted.

## 4. Draft the comment

Write it in the task's language (Portuguese task, Portuguese comment). Keep it short, for the person who reads the task next (QA, the PM, the client support), not a copy of the PR body:

```markdown
**Implemented** / **Implementado**

- <what changed, in user or behavior terms, one line each>
- <...>

**Not covered** / **Não incluído**: <only if something from the task is missing; otherwise drop this line>

PR: <url>          (or) Commit: <url>
```

- Say what the user or system now does, not which files moved. Name a file or class only when a developer reading the task needs it.
- Use the plain URL so ClickUp renders it as a link.
- If the PR is still open (not merged), say so in the draft to the user, since "done" with an open PR may be early. Don't block on it.

Show the user the draft comment, the status the task will move to, and the task as a markdown link (`[Task name](https://app.clickup.com/t/<id>)`). Then stop and wait for an OK. Apply any changes they ask for.

## 5. Post and close (after the OK)

1. `clickup_create_comment` with `entity_type: "task"`, `entity_id: <task id>`, `comment_text: <the comment>`.
2. `clickup_update_task` with `task_id` and `status: <done status>`.
3. `clickup_get_task` again and check the status changed. If either call failed, say which one; don't report the task as closed.

Reply with one line: the task link, the new status, and the linked PR or commit.

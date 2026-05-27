---
name: client-app-pr-qa
description: "Use when QAing or preparing QA for a Client App GitHub pull request: inspect PR descriptions, QA Instructions, changed files, linked Jira tickets, PR World deployment status, browser/mode preferences, Browser or Chrome flows, devtools users, feature flags, entitlements, and produce a QA plan with pass/fail criteria and evidence."
---

# Client App PR QA

Use this skill to plan or run manual QA for `client_app` pull requests. Always QA against the PR World, not local dev or staging, unless the user explicitly asks for a different target.

## Resolve Context

1. Resolve the PR number.

```bash
gh pr view --json number,url,title,body,headRefName,headRefOid,baseRefName,labels,files,comments
```

If not on the PR branch, pass the PR number or URL to `gh pr view`.

2. Extract source context:
   - PR title and description, especially `QA Instructions`.
   - Changed files and focused diff with `gh pr diff <pr> --name-only` and `gh pr diff <pr>`.
   - Jira keys from PR title, body, branch, commits, and comments: `CB-[0-9]+`.
   - Jira details with `jira issue view CB-123456 --plain` when the CLI has access.

3. Infer affected app areas from paths and diff:
   - `src/app/routed-eager` and `src/app/routed-lazy`: page or route behavior.
   - `src/app/shared`: shared UI, services, pipes, guards, directives, or state used across pages.
   - `src/server`: SSR, Express, headers, redirects, auth, or proxy behavior.
   - `src/environments`, config, or feature flag files: environment or rollout behavior.
   - `playwright`, `src/**/*.spec.ts`, Storybook-only files: test/story coverage context, not enough for product QA by itself.

Search changed files for routes, selectors, services, and flags before deciding what to exercise:

```bash
rg -n "router|path:|data-testid|feature.?flag|FeatureFlag|split|entitlement|permission|guard|redirect" <changed-files>
```

## Build The QA Plan

Create a short plan before touching the browser. Derive it from PR QA instructions first, then Jira acceptance criteria, then changed-file risk.

For each item include:
   - user/account type needed
   - feature flag or entitlement setup
   - exact page or workflow to exercise
   - observable pass criteria
   - failure criteria
   - evidence to capture, usually screenshot, recording, console/network note, or generated user details

Do not include vague checks. Every item needs an observable pass/fail condition.

## Preferences

Default to async QA. When running in Codex.app and the in-app Browser is available, default to the in-app Codex Browser that opens in the Codex app sidebar.

Remember user choices across runs in:

```text
~/.codex/client-app-pr-qa.preferences.json
```

Read this file before asking for browser/mode choice. If missing or invalid, use:

```json
{
  "mode": "async",
  "browser": "browser"
}
```

`browser` means the Codex.app sidebar browser, `chrome` means the user's Chrome browser, and `headless` means the first available background/headless browser automation surface.

After the user chooses a mode/browser, write the selected values back to the file with `updatedAt`. Store only:

```json
{
  "mode": "async|sync",
  "browser": "browser|chrome|headless",
  "updatedAt": "ISO-8601 timestamp"
}
```

Do not store PR URLs, user credentials, screenshots, cookies, or account details in this file.

## Resolve The PR World

The PR World URL is deterministic:

```text
https://pr-<pr-number>-client-app.crunchbase.io
https://pr-<pr-number>-client-app.crunchbase.io/storybook
```

Prefer the GitHub Actions comment when available. The workflow writes one PR comment containing marker `<!-- pr-world-build-status-comment -->`. In `.github/workflows/pull-request.yml`, successful world output includes:
   - heading `PR World Ready` while checks continue, then `Build Success`
   - `The PR world is available at [pr-<pr>-client-app.crunchbase.io](...)`
   - Storybook URL
   - commit SHA and update timestamp

Find it with:

```bash
gh pr view <pr> --json comments --jq '.comments[].body' | rg -C 8 'pr-world-build-status-comment|PR World|Build Success|Build Failure|pr-[0-9]+-client-app'
```

Check Crunchbase network access before blaming the PR World:

```bash
curl -I https://www.stage.crunchbase.io
tailscale status
```

If `stage` is unreachable or Tailscale is disconnected, report that network access is blocking QA.

Check the world:

```bash
curl -IL --max-redirs 5 https://pr-<pr-number>-client-app.crunchbase.io
```

If the world is missing, expired, or redirects to `www.crunchbase.com`, rebuild it. Prefer rerunning the latest `pull-request.yml` run for the PR branch. Use `gh pr update-branch <pr>` only when rerun is unavailable or the branch actually needs updating, because it mutates the PR branch.

```bash
HEAD_BRANCH="$(gh pr view <pr> --json headRefName --jq .headRefName)"
gh run list --workflow pull-request.yml --branch "$HEAD_BRANCH" --limit 10
gh run rerun <run-id>
gh run view <run-id> --json status,conclusion,jobs,url
```

Poll every few minutes until `docker-build` and `build-world` have succeeded, or until the PR World URL works. If CI is still running, keep the user updated with current job state and next check time.

## Choose QA Mode And Browser

Before running browser QA, show the QA plan and ask for mode and browser in one prompt. Use Glimpse/Glimpse UI if available; otherwise use a compact text prompt.

Detect available browser surfaces first. Offer only options that are actually available in the current environment:
   - `browser`: Codex in-app Browser, the headed browser that opens in the Codex.app sidebar. Offer when running in Codex.app and the Browser plugin/tool is available. This is the default when available.
   - `chrome`: user's main Chrome through the Codex Chrome Extension. Offer when Chrome control is available.
   - `headless`: a background/headless browser automation surface, such as Playwright MCP or local Playwright. Offer one headless option when available, usually for async QA.

Try to offer at least one headless browser and one headed browser the user can follow along with. If Codex.app is available, include the in-app sidebar browser as a headed option. If one class is unavailable, say so briefly in the prompt. Do not invent browser choices that are not callable in the current session.

Use the remembered preference as the default only if that browser is available. Otherwise default in this order:
   - `async/browser` when the Codex.app sidebar browser is available
   - `async/chrome` when Chrome is the first available headed browser
   - `async/headless` when no headed browser is available

Use single-letter options, keep the default visually clear, and accept `y`, `yes`, or `go` for the default. Only pair `sync` with headed browsers unless the user explicitly asks for artifact-based checkpointing with a headless browser.

```text
Default: <letter>

A. async + Codex in-app Browser (visible sidebar in Codex.app)
B. sync + Codex in-app Browser (visible sidebar in Codex.app)
C. async + Headless browser (background automation)
D. async + Chrome (user's main Chrome)
E. sync + Chrome (user's main Chrome)

Reply with the letter, or `y`, `yes`, or `go` for the default. I will remember the choice.
```

If using Glimpse, present the same detected options and make the default visually clear. Accept single-click selection plus Enter/confirm for the default.

Browser choices:
   - `browser`: Codex in-app Browser. This opens in the Codex.app sidebar and is visible to the user. Use by default for normal PR World QA when available.
   - `chrome`: user's main Chrome through the Codex Chrome Extension. Use when the user chooses Chrome, wants to watch in their browser, needs existing cookies/profile state, or wants an already-open tab claimed.
   - `headless`: background browser automation not directly visible to the user. Use when the user chooses async/background QA or no headed browser is available.

If Chrome is selected but the extension/native host is unavailable, report the blocker and ask before falling back to Browser.

If asynchronous:
   - run the plan independently
   - capture screenshots or recordings for meaningful checkpoints
   - report each item as pass, fail, or blocked with evidence

If synchronous:
   - show the QA plan first
   - tell the user you will control the browser and assume they are watching
   - after each verification point, state pass/fail and ask whether they agree
   - wait for the user's response before continuing

## Run Browser QA

Use the selected browser. Use the Browser plugin for `browser`, Chrome for `chrome`, and the best available Playwright/MCP/local automation surface for `headless`.

At the start of each QA run, create an artifact directory outside the repo and write all generated files there: screenshots, recordings, annotated images, reports, logs, scratch JSON, downloaded files, and temporary browser artifacts. Browser tooling must not leave state directories like `.playwright-mcp` in the repo. Prefer:

```bash
ARTIFACT_DIR="$(mktemp -d "${TMPDIR:-/tmp}/client-app-pr-qa-<pr-number>-XXXXXX")"
```

Do not create QA artifacts in the repo worktree unless the user explicitly asks for a durable repo file. If a browser tool still creates repo-local artifacts such as `.playwright-mcp`, move them into the artifact directory before reporting completion. Return absolute artifact paths in the report.

Open the PR World root first, then the exact paths in the plan. Also use Storybook on the same PR World when changed components have relevant stories.

Use `/devtools/user-switcher` to create and switch test users. The devtool creates the user, logs in automatically, and displays name, email, and password for later reuse. Record only the generated test-user credentials needed for the QA handoff.

Use devtools feature flag tools when the feature is flagged off by default. Record any flag changes in the report.

Only modify users created during this QA session. If a test needs special entitlements, use the PR World's Kubernetes namespace and update only the generated user.

```bash
NAMESPACE="pr-<pr-number>-client-app"
kubectl get pods -n "$NAMESPACE"
kubectl exec -it -n "$NAMESPACE" <client-app-pod> -- /bin/sh
```

Example entitlement patch from inside the pod:

```bash
MODUSERID="<created-user-id>"
curl -X PATCH \
  -H "X-Cb-Internal-Client: true" \
  -H "X-Cb-Internal-User-Id: 1f3f69df-8348-449d-b00a-9af632428ab2" \
  -H "X-Cb-Internal-Entitlement-Ids: admin,super-admin,root-admin" \
  -H "Accept: application/json" \
  -H "Content-Type: application/json" \
  "${GATEWAY_HOST}/v4/cb/users/${MODUSERID}/entitlements" \
  -d '{"acl":{"super-admin":true}}'
```

Never use this pattern on existing real users or users not created with `/devtools/user-switcher`.

Evidence screenshots should show the full visible browser viewport, not only a tight crop of the changed element. Use viewport screenshots as primary evidence (`fullPage: false` or equivalent). If the changed element is hard to spot and tooling allows it, provide an annotated viewport screenshot with a box/callout around the element. Element-only screenshots can be supplementary, but not the only evidence.

## Report

Return:
   - PR URL and PR World URL
   - context used: PR QA instructions, Jira keys, changed-file areas
   - setup: generated users, flags, entitlements, network or CI caveats
   - pass/fail table with criteria and evidence
   - failures with exact observed behavior, URL, screenshot/recording path, console/network signal when relevant
   - blocked items and the next concrete unblock step

Mark the QA run passed only when all explicit PR QA instructions and all critical diff/Jira-derived flows pass on the current PR World.

When QA passes, inspect the PR author and current labels:

```bash
gh pr view <pr> --json author,labels --jq '{author: .author.login, labels: [.labels[].name]}'
gh api user --jq .login
```

If the PR author is the current authenticated GitHub user, do not offer or apply `QA Approved`; report that label approval is skipped for the user's own PR.

For PRs not authored by the current user, ask before changing labels. Offer to add `QA Approved` and remove `QA Ready` / `QA In Progress` only if those ready/in-progress labels are currently applied. Treat label matching case-insensitively, but use the repo's exact label names in `gh` commands.

If the user approves:

```bash
gh pr edit <pr> --add-label "QA Approved" --remove-label "<exact QA Ready label>" --remove-label "<exact QA In Progress label>"
```

Do not offer or apply `QA Approved` for failed or blocked QA. If creating a report file, write it to the run artifact directory by default. Only use `.agent.report.md` or `.agent.report.txt` in the repo when the user explicitly asks for a repo-local durable report.

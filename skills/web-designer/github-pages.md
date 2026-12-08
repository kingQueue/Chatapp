---
name: github-pages
description: Editing and publishing GitHub Pages sites with the GitHub CLI tools.
---
# GitHub Pages with the GitHub CLI tools

1. `gh_status` - confirm the CLI is signed in (the user signs in once with `gh auth login`).
2. `gh_repo_view {"repo": "owner/name"}` - default branch, homepage, visibility.
3. `gh_repo_clone {"repo": "owner/name"}` - clones into `repos/<name>` in the project. Then use
   `read_text` / `write_text` with paths like `repos/<name>/index.html`.
4. `gh_git {"dir": "repos/<name>", "action": "pull"}` before editing an existing clone.
5. Edit, then `web_check {"path": "repos/<name>/index.html"}`.
6. `gh_git` actions in order: `status` → `diff` → `branch` (optional, `"branch": "redesign"`) →
   `stage` with explicit `paths` → `commit` with a message → `push`.
   Pushing the default branch publishes the site; push a branch and use `gh_pr_create` when the user
   wants to review first.
7. `gh_pages_status {"repo": "owner/name"}` - Pages source, URL and latest build status.
   `gh_pages_enable {"repo": "owner/name", "branch": "main", "path": "/"}` turns Pages on.
8. `gh_repo_create {"name": "sushi-site", "visibility": "public"}` makes a new repo when asked.

Rules: never force-push, never rewrite history, never commit `.webcheck/` screenshots or secrets.
Buildless sites deploy from the branch root; React/Vite sites need a GitHub Actions workflow.
Report the commit hash and the live URL (`https://<owner>.github.io/<repo>/`).

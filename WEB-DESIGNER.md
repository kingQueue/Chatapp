# Juniper, the web designer agent

**Juniper** is a Character Room character that designs and builds websites from short, vague prompts
("a fun site for a sushi place, bonsai style"), checks them in a real headless browser, and can
publish them to GitHub Pages. She runs on a local Ollama model, `qwen4:latest` by default. Qwen 4 has
native tool calling and vision, so Juniper can look at screenshots of her own pages.

## What she can use

| Tool (adapter) | What it does |
| --- | --- |
| Read / Write project files | Create and edit `index.html`, `styles.css`, `script.js` and other text files in her project folder. |
| Web design skills (`design_skills`) | Short bundled guides in `skills/web-designer/` plus the full upstream skills listed below. `design_search` queries the UI UX Pro Max database of styles, palettes, font pairings and UX rules. |
| Browser page check (`web_check`) | Opens a page with Playwright (headless Chromium) at 390 px and 1440 px. Reports console errors, broken files, horizontal scrolling, missing alt text and labels, small tap targets, low-contrast text, headings and fonts. Saves screenshots in `.webcheck/`, and shows them to vision models. |
| GitHub CLI (`github_cli`) | Clone or create repos into `repos/`, pull, branch, stage, commit, push, open pull requests, check or turn on GitHub Pages, and list Actions runs. No force push, reset, history rewrite or deletion. |

### Skills

| Skill | Source | How it is used here |
| --- | --- | --- |
| Frontend Design | [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/frontend-design) | Two-pass plan-and-review, deliberate typography, restraint |
| Taste Skill | [leonxlnx/taste-skill](https://github.com/leonxlnx/taste-skill) | Art direction, reference matching, verify in the browser; industrial-brutalist sub-style |
| UI UX Pro Max | [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | Local searchable design database (`design_search`) |
| Designer Skills | [julianoczkowski/designer-skills](https://github.com/julianoczkowski/designer-skills) | design-brief, information-architecture, design-tokens, brief-to-tasks, design-review |
| Impeccable | [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | critique, audit, polish, quieter/bolder, typeset |
| shadcn | [shadcn-ui/ui](https://github.com/shadcn-ui/ui/tree/main/skills/shadcn) | Reads `components.json`, uses real component APIs |
| Webapp Testing | [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/webapp-testing) | Playwright page checks (`web_check`) |

The bundled guides are condensed for a local model's context window. The installer downloads the
full upstream skills into `data/skills/upstream/` (private and ignored by Git); Juniper can read them with
`skill_read` when she needs more detail. Their shell scripts and hooks are not run. The only upstream
script that runs is UI UX Pro Max's `search.py`, which uses only the Python standard library and is
started with fixed arguments.

## Set up (Windows)

1. Pull the model (Qwen 4 35B-A3B; check you have enough free disk space first):

   ```powershell
   ollama pull qwen4:latest
   ```

2. Install the skills, Playwright and Chromium into the Python that runs Character Room:

   ```powershell
   python install_web_designer.py --browser
   ```

3. Install and sign in to the GitHub CLI (only needed for publishing):

   ```powershell
   winget install --id GitHub.cli
   gh auth login
   ```

4. Start Character Room, then create Juniper and her **Web Studio** conversation:

   ```powershell
   python configure_web_designer.py
   ```

   The script finds `gh.exe` and a Python that has Playwright. If either is missing, pass
   `--gh "C:\Program Files\GitHub CLI\gh.exe"` or `--python C:\path\to\python.exe`. Her sites go in
   `CharacterRoom-web-projects` next to the app folder; use `--project D:\Sites` to change that.
   Use `--model` for another local model with tool calling.

5. Try it:

   ```powershell
   python configure_web_designer.py --smoke
   ```

   This asks Juniper for "a fun website for a sushi restaurant using a bonsai style" and confirms that
   a new page was written and checked in the browser.

You can also set Juniper up by hand: **Settings & backup → Manage tools** to set the GitHub CLI and Browser
page check locations, then **Edit character → Tool permissions**, and pick a project folder for the chat.

## Use

Open **Web Studio** and describe what you want in a few words. Juniper writes a three-line brief
with her assumptions, gets a design system from `design_search`, plans colors, type and layout, builds
the page, checks it, fixes the main issues, and reports what she did. Ask for "critique", "polish",
"quieter", "bolder" or "audit" to run the Impeccable passes.

To edit a GitHub Pages site, name the repository, for example
"update kingQueue/agentic_apps_website: make the footer quieter and push it". She clones it to
`repos/agentic_apps_website`, edits, checks, commits and pushes. Pushing the Pages branch publishes the
site. Say "open a pull request instead" if you want to review first.

## Limits

- Web design characters get a larger budget: 16 tool cycles, 40 calls, 8,192 output tokens and a
  32K-token context. Change these with `CHARACTER_ROOM_WEB_TOOL_CYCLES`, `CHARACTER_ROOM_WEB_TOOL_CALLS`,
  `CHARACTER_ROOM_WEB_NUM_PREDICT` and `CHARACTER_ROOM_WEB_NUM_CTX`. More context needs more memory.
- Characters cannot run npm or other shell commands. Static HTML/CSS/JS works directly on GitHub Pages.
  For React, Vite or shadcn projects, Juniper edits the source and the repository's GitHub Actions
  workflow builds it.
- Screenshots are only shown to models that report the `vision` capability in Ollama.
- GitHub actions use your signed-in `gh` account. Grant the GitHub CLI tool only to characters you trust.

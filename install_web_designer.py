"""Download the upstream web design skills and, optionally, the Playwright browser for page checks.

    python install_web_designer.py            # skills only (about 20 MB)
    python install_web_designer.py --browser  # also: pip install playwright + Chromium (about 300 MB)

Skills are sparse-cloned into data/skills/upstream/ (private, git-ignored). Run again to update.
Only text guides are read by characters; the one script that runs is UI UX Pro Max's
stdlib-only search.py, launched by the design_search tool with fixed arguments.
"""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
UPSTREAM = ROOT / 'data' / 'skills' / 'upstream'
SOURCES = {
    # folder name: (repository, sparse paths, licence)
    'anthropic-skills': ('https://github.com/anthropics/skills', ['skills/frontend-design', 'skills/webapp-testing'], 'Apache-2.0'),
    'taste-skill': ('https://github.com/leonxlnx/taste-skill', ['skills/taste-skill/SKILL.md', 'skills/taste-skill/references', 'skills/taste-skill/library'], 'MIT'),
    'ui-ux-pro-max': ('https://github.com/nextlevelbuilder/ui-ux-pro-max-skill', ['.claude/skills/ui-ux-pro-max'], 'MIT'),
    'designer-skills': ('https://github.com/julianoczkowski/designer-skills',
                        ['design-brief', 'design-flow', 'design-review', 'design-tokens', 'brief-to-tasks',
                         'frontend-design', 'information-architecture', 'grill-me'], 'Apache-2.0'),
    'impeccable': ('https://github.com/pbakaus/impeccable', ['.claude/skills/impeccable'], 'Apache-2.0'),
    'shadcn': ('https://github.com/shadcn-ui/ui', ['skills/shadcn'], 'MIT'),
}


def git(*args, cwd=None):
    executable = shutil.which('git')
    if not executable:
        raise SystemExit('Install Git for Windows first: https://git-scm.com/download/win')
    subprocess.run([executable, *args], cwd=cwd, check=True)


def install_skills():
    UPSTREAM.mkdir(parents=True, exist_ok=True)
    for folder, (url, paths, licence) in SOURCES.items():
        target = UPSTREAM / folder
        print(f'• {folder} ({licence}) from {url}', flush=True)
        if (target / '.git').is_dir():
            git('-C', str(target), 'sparse-checkout', 'set', '--no-cone', *paths)
            git('-C', str(target), 'pull', '--ff-only', '--depth', '1')
        else:
            if target.exists():
                shutil.rmtree(target)
            git('clone', '--depth', '1', '--filter=blob:none', '--sparse', '--no-recurse-submodules', url, str(target))
            git('-C', str(target), 'sparse-checkout', 'set', '--no-cone', *paths)
    print(f'Skills installed in {UPSTREAM}', flush=True)


def install_browser():
    python = Path(sys.executable)
    if python.stem.lower() == 'pythonw':
        python = python.with_name('python.exe')
    subprocess.run([str(python), '-m', 'pip', 'install', '--upgrade', 'playwright'], check=True)
    subprocess.run([str(python), '-m', 'playwright', 'install', 'chromium'], check=True)
    print(f'Playwright and Chromium installed for {python}. Use this path as the Browser page check location.', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--browser', action='store_true', help='Also install Playwright and Chromium for web_check.')
    parser.add_argument('--skip-skills', action='store_true', help='Only install the browser.')
    args = parser.parse_args()
    if not args.skip_skills:
        install_skills()
    if args.browser:
        install_browser()


if __name__ == '__main__':
    main()

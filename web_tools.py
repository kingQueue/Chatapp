"""Web designer adapters for Character Room.

Three permission-checked adapters that a character can be granted:

* ``design_skills`` - reads bundled web-design skill guides and installed upstream skills, and
  searches the UI UX Pro Max design database (installed by ``install_web_designer.py``).
* ``web_check`` - renders a project HTML file in headless Chromium with Playwright, audits layout,
  accessibility and errors, and saves screenshots under ``.webcheck/`` in the project.
* ``github_cli`` - a fixed set of GitHub CLI and Git operations for cloning, editing and publishing
  repositories (for example GitHub Pages sites) inside ``repos/`` in the assigned project.

No operation accepts shell text or model-written code. Every path stays inside the project.
"""
import base64
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

APP_ROOT = Path(__file__).resolve().parent
SKILLS_DIR = APP_ROOT / 'skills' / 'web-designer'
UPSTREAM_DIR = APP_ROOT / 'data' / 'skills' / 'upstream'
RUNNER = APP_ROOT / 'web_check_runner.py'
WEBCHECK_DIR = '.webcheck'
REPO = re.compile(r'^[A-Za-z0-9][A-Za-z0-9-]{0,38}/(?!-)[A-Za-z0-9._-]{1,100}$')
NAME = re.compile(r'^(?!-)[A-Za-z0-9._-]{1,100}$')
BRANCH = re.compile(r'^(?!-)(?!.*\.\.)(?!.*//)[A-Za-z0-9._/-]{1,100}(?<![./])$')
GIT_ACTIONS = ('status', 'diff', 'log', 'pull', 'branch', 'stage', 'commit', 'push')

ADAPTERS = {
    'design_skills': ('Web design skills', [
        ('skill_list', 'List the web design skills (bundled guides and installed upstream skills) with one-line descriptions.', {}),
        ('skill_read', 'Read a web design skill by name, in pages of up to 200 lines. Read "workflow" first for the overall process.', {'name': 'string', 'start_line': 'integer'}),
        ('design_search', 'Search the UI UX Pro Max design database. mode "design-system" returns a palette, font pairing, page pattern and checklist for a new page; "domain" searches one concern (domain: style, color, typography, landing, product, ux, icons, chart, google-fonts, web); "stack" gives stack notes (stack: html-tailwind, shadcn, react, nextjs, astro, vue, svelte). query: 2-6 words.', {'query': 'string', 'mode': 'string', 'domain': 'string', 'stack': 'string'}),
    ]),
    'web_check': ('Browser page check (Playwright)', [
        ('web_check', 'Render a project HTML file in headless Chromium at mobile and desktop widths. Returns console errors, failed requests, horizontal overflow, missing alt text and labels, small tap targets, low-contrast text, heading outline, loaded fonts and screenshot paths. Optional widths (e.g. [390,1440]), click (CSS selectors to click first) and full_page.', {'path': 'string', 'widths': 'array', 'click': 'array', 'full_page': 'boolean'}),
    ]),
    'github_cli': ('GitHub CLI', [
        ('gh_status', 'Show which GitHub account the GitHub CLI is signed in to.', {}),
        ('gh_repo_view', 'Show a repository: description, default branch, homepage (Pages URL) and visibility. repo is owner/name.', {'repo': 'string'}),
        ('gh_repo_clone', 'Clone owner/name into repos/<name> in the project, or update nothing if it already exists. Edit its files with the file tools using repos/<name>/... paths.', {'repo': 'string'}),
        ('gh_repo_create', 'Create a new GitHub repository for the signed-in account and clone it into repos/<name>. visibility: private (default) or public.', {'name': 'string', 'visibility': 'string', 'description': 'string'}),
        ('gh_git', 'Git in a cloned repo under repos/. dir is e.g. repos/site. Actions: status, diff, log, pull, branch (create or switch to "branch"), stage (explicit "paths" relative to dir), commit ("message"), push (current branch to origin). No force push, reset, rebase or delete.', {'dir': 'string', 'action': 'string', 'paths': 'array', 'message': 'string', 'branch': 'string'}),
        ('gh_pr_create', 'Open a pull request from the current branch of a cloned repo. dir is e.g. repos/site; base defaults to the default branch.', {'dir': 'string', 'title': 'string', 'body': 'string', 'base': 'string'}),
        ('gh_pages_status', 'Show GitHub Pages settings, public URL and the latest build status for owner/name.', {'repo': 'string'}),
        ('gh_pages_enable', 'Turn on GitHub Pages for owner/name, publishing a branch (default main) from path "/" or "/docs".', {'repo': 'string', 'branch': 'string', 'path': 'string'}),
        ('gh_runs', 'List the 5 most recent GitHub Actions runs (including Pages deployments) for owner/name.', {'repo': 'string'}),
    ]),
}
REQUIRED = {'skill_list': [], 'skill_read': ['name'], 'design_search': ['query', 'mode'], 'web_check': ['path'],
            'gh_status': [], 'gh_repo_view': ['repo'], 'gh_repo_clone': ['repo'], 'gh_repo_create': ['name'],
            'gh_git': ['dir', 'action'], 'gh_pr_create': ['dir', 'title'], 'gh_pages_status': ['repo'],
            'gh_pages_enable': ['repo'], 'gh_runs': ['repo']}
ENUMS = {('design_search', 'mode'): ['design-system', 'domain', 'stack'],
         ('design_search', 'domain'): ['style', 'color', 'typography', 'landing', 'product', 'ux', 'icons', 'chart', 'google-fonts', 'web'],
         ('design_search', 'stack'): ['html-tailwind', 'shadcn', 'react', 'nextjs', 'astro', 'vue', 'svelte'],
         ('gh_git', 'action'): list(GIT_ACTIONS), ('gh_repo_create', 'visibility'): ['private', 'public'],
         ('gh_pages_enable', 'path'): ['/', '/docs']}
ITEMS = {'widths': 'integer', 'click': 'string', 'paths': 'string'}
BUILT_IN = {'design_skills'}
GUIDES = {
    'design_skills': {'summary': 'Read web design skill guides and search a local design database for palettes, fonts and UX rules.', 'tasks': ['Read bundled and installed design skills', 'Search styles, palettes, font pairings and UX guidelines'], 'access': 'Reads skill files that ship with Character Room or that install_web_designer.py downloaded. Runs only the installed UI UX Pro Max search script with fixed arguments.'},
    'web_check': {'summary': 'Open project web pages in a headless browser to check layout, errors and accessibility.', 'tasks': ['Render pages at mobile and desktop widths', 'Report console errors, overflow, contrast and labelling problems', 'Save screenshots in .webcheck/'], 'access': 'Runs the bundled Playwright runner with the configured Python. Pages may load their own web assets such as fonts and CDN scripts.'},
    'github_cli': {'summary': 'Clone, edit, commit, push and publish GitHub repositories, including GitHub Pages sites.', 'tasks': ['Clone or create repositories in repos/', 'Commit and push changes', 'Open pull requests', 'Check and enable GitHub Pages'], 'access': 'Uses your signed-in GitHub CLI account. Pushing a Pages branch publishes the site publicly. No force push, history rewrite, deletion or secret access.'},
}
LABELS = {'skill_list': 'List design skills', 'skill_read': 'Read a design skill', 'design_search': 'Search the design database',
          'web_check': 'Check a page in a headless browser', 'gh_status': 'Check GitHub sign-in', 'gh_repo_view': 'View a repository',
          'gh_repo_clone': 'Clone a repository', 'gh_repo_create': 'Create a repository', 'gh_git': 'Commit, pull and push',
          'gh_pr_create': 'Open a pull request', 'gh_pages_status': 'Check GitHub Pages', 'gh_pages_enable': 'Turn on GitHub Pages',
          'gh_runs': 'List Actions runs'}


def extend_properties(operation, properties):
    """Add item types and enums to the generic tool schema properties."""
    for key, kind in ITEMS.items():
        if key in properties:
            properties[key]['items'] = {'type': kind}
    for (op, key), values in ENUMS.items():
        if op == operation and key in properties:
            properties[key]['enum'] = values
    return properties


def _executable(location):
    path = Path(location)
    if not path.is_absolute() or not path.is_file() or (os.name == 'nt' and path.suffix.lower() != '.exe'):
        raise ValueError('Configure the absolute path to the installed executable (.exe), not a shell script or command line.')
    return str(path.resolve())


def validate_location(adapter, location):
    if adapter in BUILT_IN:
        return ''
    if adapter in ('github_cli', 'web_check') and location:
        return _executable(location)
    return location


def _python():
    python = Path(sys.executable)
    if python.stem.lower() == 'pythonw':
        python = python.with_name('python.exe')
    return python


def discover():
    found = {'design_skills': '', 'github_cli': shutil.which('gh') or '', 'web_check': ''}
    if not found['github_cli'] and os.name == 'nt':
        for base in (os.environ.get('PROGRAMFILES', r'C:\Program Files'), os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Programs')):
            candidate = Path(base) / 'GitHub CLI' / 'gh.exe'
            if candidate.is_file():
                found['github_cli'] = str(candidate)
                break
    try:
        import importlib.util
        if importlib.util.find_spec('playwright'):
            found['web_check'] = str(_python())
    except (ImportError, ValueError):
        pass
    return found


def budget(adapters):
    """Larger output and tool budgets for characters that write whole web pages."""
    if not set(adapters) & set(ADAPTERS):
        return None
    env = os.environ.get
    return {'cycles': int(env('CHARACTER_ROOM_WEB_TOOL_CYCLES', 16)), 'calls': int(env('CHARACTER_ROOM_WEB_TOOL_CALLS', 40)),
            'num_predict': int(env('CHARACTER_ROOM_WEB_NUM_PREDICT', 8192)), 'num_ctx': int(env('CHARACTER_ROOM_WEB_NUM_CTX', 32768))}


# ---------------------------------------------------------------- design skills

def _front_matter(text):
    meta = {}
    if text.startswith('---'):
        end = text.find('\n---', 3)
        if end > 0:
            for line in text[3:end].splitlines():
                if ':' in line:
                    key, value = line.split(':', 1)
                    meta[key.strip()] = value.strip().strip('"\'>- ')
    return meta


def skill_index():
    """Map skill names to files. Bundled guides win over upstream skills with the same name."""
    index = {}
    if UPSTREAM_DIR.is_dir():
        for path in sorted(UPSTREAM_DIR.rglob('SKILL.md')):
            if any(part.startswith('.') and part not in ('.claude',) for part in path.relative_to(UPSTREAM_DIR).parts):
                continue
            name = path.parent.name
            text = path.read_text(encoding='utf-8', errors='replace')
            meta = _front_matter(text)
            key = 'upstream/' + (meta.get('name') or name)
            if key in index:
                key += '@' + path.relative_to(UPSTREAM_DIR).parts[0]
            index.setdefault(key, {'name': key, 'path': path, 'description': meta.get('description', '')[:240], 'source': 'installed upstream'})
            for reference in sorted(path.parent.glob('reference*/*.md'))[:60]:
                index.setdefault(key + '/' + reference.stem, {'name': key + '/' + reference.stem, 'path': reference, 'description': 'Reference for ' + key, 'source': 'installed upstream'})
    for path in sorted(SKILLS_DIR.glob('*.md')):
        meta = _front_matter(path.read_text(encoding='utf-8'))
        name = meta.get('name') or path.stem
        index[name] = {'name': name, 'path': path, 'description': meta.get('description', ''), 'source': 'bundled'}
    return index


def skill_list():
    index = skill_index()
    bundled = [{'name': v['name'], 'description': v['description']} for v in index.values() if v['source'] == 'bundled']
    upstream = [{'name': v['name'], 'description': v['description']} for v in index.values() if v['source'] != 'bundled' and v['name'].count('/') == 1]
    return {'bundled': bundled, 'installed_upstream': upstream[:80], 'upstream_installed': UPSTREAM_DIR.is_dir(),
            'tip': 'Bundled guides are short and written for this app. Read upstream skills only for detail; their shell commands are not available here.'}


def skill_read(name, start_line=1):
    if not isinstance(name, str) or not 1 <= len(name) <= 200:
        raise ValueError('Supply a skill name from skill_list.')
    index = skill_index()
    entry = index.get(name) or index.get(name.lower()) or index.get('upstream/' + name)
    if not entry:
        raise ValueError('Unknown skill. Available: ' + ', '.join(sorted(index))[:3000])
    if type(start_line) is not int or start_line < 1:
        raise ValueError('start_line must be a positive integer.')
    lines = entry['path'].read_text(encoding='utf-8', errors='replace').splitlines()
    page = lines[start_line - 1:start_line - 1 + 200]
    content = '\n'.join(page)[:20000]
    next_line = start_line + len(page)
    return {'name': entry['name'], 'source': entry['source'], 'content': content, 'start_line': start_line,
            'total_lines': len(lines), 'next_line': next_line if next_line <= len(lines) else None}


def _search_script():
    if not UPSTREAM_DIR.is_dir():
        return None
    for path in UPSTREAM_DIR.rglob('ui-ux-pro-max/scripts/search.py'):
        return path
    return None


def design_search(query, mode, domain='', stack=''):
    if not isinstance(query, str) or not 2 <= len(query.strip()) <= 120 or query.strip().startswith('-'):
        raise ValueError('Supply a short search query of 2-120 characters.')
    if mode not in ENUMS[('design_search', 'mode')]:
        raise ValueError('mode must be design-system, domain or stack.')
    script = _search_script()
    if not script:
        raise ValueError('The UI UX Pro Max database is not installed. Run install_web_designer.py on the PC, then retry. Meanwhile read the bundled ui-ux-pro-max skill.')
    argv = [str(_python()), '-I', str(script), query.strip(), '--format', 'markdown']
    if mode == 'design-system':
        argv += ['--design-system']
    elif mode == 'domain':
        if domain not in ENUMS[('design_search', 'domain')]:
            raise ValueError('Choose a domain: ' + ', '.join(ENUMS[('design_search', 'domain')]))
        argv += ['--domain', domain, '--max-results', '3']
    else:
        if stack not in ENUMS[('design_search', 'stack')]:
            raise ValueError('Choose a stack: ' + ', '.join(ENUMS[('design_search', 'stack')]))
        argv += ['--stack', stack, '--max-results', '3']
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith('PYTHON')}
    env['PYTHONIOENCODING'] = 'utf-8'
    result = subprocess.run(argv, cwd=script.parent.parent, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, timeout=60, env=env, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    output = result.stdout.decode('utf-8', 'replace')
    if result.returncode:
        raise ValueError('Design search failed: ' + output[-2000:])
    return {'query': query.strip(), 'mode': mode, 'result': output[:14000],
            'note': 'Suggestions only. Keep what fits the brief and replace generic choices.'}


# ---------------------------------------------------------------- browser check

def web_check(root, location, args):
    import tool_runtime
    page = tool_runtime.scoped(root, args.get('path', 'index.html'))
    if not page.is_file() or page.suffix.lower() not in ('.html', '.htm'):
        raise ValueError('Choose an existing .html file in the project, e.g. index.html.')
    widths = args.get('widths') or [390, 1440]
    if not isinstance(widths, list) or not 1 <= len(widths) <= 4 or any(type(w) is not int or not 320 <= w <= 2560 for w in widths):
        raise ValueError('widths must be 1-4 integers between 320 and 2560.')
    click = args.get('click') or []
    if not isinstance(click, list) or len(click) > 5 or any(not isinstance(s, str) or not 1 <= len(s) <= 200 for s in click):
        raise ValueError('click must be up to 5 CSS selectors.')
    output = Path(root) / WEBCHECK_DIR
    output.mkdir(exist_ok=True)
    tool_runtime.scoped(root, WEBCHECK_DIR, True)
    request = {'page': str(page), 'root': str(Path(root).resolve()), 'output': str(output), 'widths': widths,
               'click': click, 'full_page': args.get('full_page') is True}
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith('PYTHON')}
    result = subprocess.run([_executable(location), '-I', str(RUNNER)], input=json.dumps(request).encode('utf-8'),
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=150, env=env, cwd=root,
                            creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    try:
        report = json.loads(result.stdout.decode('utf-8'))
    except ValueError:
        detail = result.stderr.decode('utf-8', 'replace')[-2500:]
        if 'No module named' in detail and 'playwright' in detail:
            detail = 'Playwright is not installed for the configured Python. Run install_web_designer.py --browser.'
        raise ValueError('Browser check failed: ' + detail)
    if not report.get('ok'):
        raise ValueError(report.get('error', 'Browser check failed.'))
    report.pop('ok', None)
    report['page'] = str(page.relative_to(Path(root).resolve()))
    return report


def vision_images(root, result, limit=2):
    """Return base64 PNG screenshots named in a web_check result (viewport shots first)."""
    import tool_runtime
    images = []
    for shot in (result.get('screenshots') or [])[:limit]:
        try:
            path = tool_runtime.scoped(root, shot)
            if path.suffix.lower() == '.png' and path.stat().st_size <= 4_000_000:
                images.append(base64.b64encode(path.read_bytes()).decode('ascii'))
        except (ValueError, OSError):
            continue
    return images


# ---------------------------------------------------------------- GitHub CLI

def _clean_env():
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    env.update(GH_PROMPT_DISABLED='1', GH_NO_UPDATE_NOTIFIER='1', NO_COLOR='1', GIT_TERMINAL_PROMPT='0', GCM_INTERACTIVE='Never')
    return env


def _run(argv, cwd, timeout=120, env=None):
    result = subprocess.run(argv, cwd=cwd, env=env or _clean_env(), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, timeout=timeout, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    output = result.stdout.decode('utf-8', 'replace')
    if result.returncode:
        raise ValueError('Command failed: ' + output[-4000:])
    return output[:30000]


def _repo(value):
    if not isinstance(value, str) or not REPO.fullmatch(value.strip()):
        raise ValueError('Use owner/name for the repository, e.g. kingQueue/agentic_apps_website.')
    return value.strip()


def _git_path(git_location):
    git = git_location or shutil.which('git')
    if not git:
        raise ValueError('Git is not installed or not registered. Install Git for Windows or register it under Manage tools.')
    return _executable(git)


def _git_prefix(git, gh, private, workdir):
    hooks = Path(private) / 'empty-hooks'
    hooks.mkdir(parents=True, exist_ok=True)
    helper = '!"' + Path(gh).as_posix() + '" auth git-credential'
    prefix = [git, '--no-pager', '--literal-pathspecs', '-c', 'core.hooksPath=' + str(hooks), '-c', 'core.fsmonitor=false',
              '-c', 'core.attributesFile=' + os.devnull, '-c', 'commit.gpgsign=false', '-c', 'core.quotePath=false',
              '-c', 'credential.helper=', '-c', 'credential.https://github.com.helper=' + helper,
              '-c', 'protocol.allow=never', '-c', 'protocol.https.allow=always']
    if workdir is not None:
        prefix += ['-C', str(workdir)]
    return prefix


def _git_env(gh):
    env = _clean_env()
    env.update(GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull, GIT_ATTR_NOSYSTEM='1')
    # Commits are attributed to the signed-in GitHub account when the CLI can tell us who that is.
    try:
        login = _run([gh, 'api', 'user', '--jq', '.login + "|" + (.id|tostring)'], None, 30).strip().split('|')
        if len(login) == 2 and NAME.fullmatch(login[0]):
            email = f'{login[1]}+{login[0]}@users.noreply.github.com'
            env.update(GIT_AUTHOR_NAME=login[0], GIT_COMMITTER_NAME=login[0], GIT_AUTHOR_EMAIL=email, GIT_COMMITTER_EMAIL=email)
    except (ValueError, OSError, subprocess.TimeoutExpired):
        pass
    env.setdefault('GIT_AUTHOR_NAME', 'Character Room')
    env.setdefault('GIT_COMMITTER_NAME', 'Character Room')
    env.setdefault('GIT_AUTHOR_EMAIL', 'character-room@localhost')
    env.setdefault('GIT_COMMITTER_EMAIL', 'character-room@localhost')
    return env


def _clone_dir(root, value):
    import tool_runtime
    if not isinstance(value, str) or not value.replace('\\', '/').startswith('repos/'):
        raise ValueError('dir must be a cloned repository under repos/, e.g. repos/my-site.')
    folder = tool_runtime.scoped(root, value, True)
    if folder.parent != Path(root).resolve() / 'repos' or not folder.is_dir():
        raise ValueError('Clone the repository first with gh_repo_clone; dir is repos/<name>.')
    gitdir = folder / '.git'
    if not gitdir.is_dir() or tool_runtime.reparse(gitdir):
        raise ValueError('That folder is not a normal Git clone.')
    config = (gitdir / 'config').read_text(encoding='utf-8', errors='replace') if (gitdir / 'config').exists() else ''
    if re.search(r'^\s*\[\s*(filter|include|includeIf|alias|extensions|submodule|core\s*\]\s*[^\[]*sshCommand)\b', config, re.I | re.M):
        raise ValueError('This clone has Git configuration that can run programs. Use standard Git manually for it.')
    return folder


def _current_branch(prefix, env):
    return _run(prefix + ['rev-parse', '--abbrev-ref', 'HEAD'], None, 30, env).strip()


def gh_git(root, gh, git, private, args):
    action = args.get('action')
    if action not in GIT_ACTIONS:
        raise ValueError('Choose one of: ' + ', '.join(GIT_ACTIONS) + '.')
    folder = _clone_dir(root, args.get('dir'))
    env = _git_env(gh) if action in ('commit', 'push', 'pull') else _git_env_light()
    prefix = _git_prefix(git, gh, private, folder)
    if action == 'status':
        return {'branch': _current_branch(prefix, env), 'output': _run(prefix + ['status', '--short', '--branch'], None, 30, env)}
    if action == 'diff':
        return {'output': _run(prefix + ['diff', '--no-ext-diff', '--no-textconv', '--stat', '--patch', 'HEAD', '--', '.'], None, 30, env)[:20000]}
    if action == 'log':
        return {'output': _run(prefix + ['log', '-10', '--format=%h %ad %s', '--date=short'], None, 30, env)}
    if action == 'pull':
        return {'output': _run(prefix + ['pull', '--ff-only', '--no-rebase'], None, 180, env)}
    if action == 'branch':
        branch = args.get('branch')
        if not isinstance(branch, str) or not BRANCH.fullmatch(branch):
            raise ValueError('Supply a simple branch name such as redesign or site/bonsai.')
        exists = subprocess.run(prefix + ['show-ref', '--verify', '--quiet', 'refs/heads/' + branch], env=env,
                                creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0)).returncode == 0
        return {'branch': branch, 'output': _run(prefix + (['switch', branch] if exists else ['switch', '-c', branch]), None, 30, env)}
    if action == 'stage':
        import tool_runtime
        paths = args.get('paths')
        if not isinstance(paths, list) or not 1 <= len(paths) <= 50:
            raise ValueError('Stage 1-50 explicit files, relative to the repository folder.')
        checked = []
        for value in paths:
            if not isinstance(value, str) or value.replace('\\', '/').split('/')[0] == WEBCHECK_DIR:
                raise ValueError('Stage repository files only; .webcheck screenshots stay out of commits.')
            target = tool_runtime.scoped(folder, value, True)
            checked.append(str(target.relative_to(folder)))
        return {'staged': checked, 'output': _run(prefix + ['add', '--all', '--'] + checked, None, 30, env)}
    if action == 'commit':
        message = args.get('message')
        if not isinstance(message, str) or not 1 <= len(message.strip()) <= 1000:
            raise ValueError('Supply a commit message of 1-1000 characters.')
        output = _run(prefix + ['commit', '--no-verify', '-m', message.strip()], None, 60, env)
        return {'commit': _run(prefix + ['rev-parse', '--short', 'HEAD'], None, 30, env).strip(), 'output': output}
    branch = _current_branch(prefix, env)
    if branch == 'HEAD':
        raise ValueError('Switch to a branch before pushing.')
    output = _run(prefix + ['push', '--porcelain', 'origin', 'HEAD:refs/heads/' + branch], None, 180, env)
    remote = _run(prefix + ['remote', 'get-url', 'origin'], None, 30, env).strip()
    return {'pushed': branch, 'commit': _run(prefix + ['rev-parse', '--short', 'HEAD'], None, 30, env).strip(), 'remote': remote, 'output': output}


def _git_env_light():
    env = _clean_env()
    env.update(GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull, GIT_ATTR_NOSYSTEM='1')
    return env


def github(root, operation, gh_location, git_location, private, args):
    import tool_runtime
    gh = _executable(gh_location)
    root = Path(root).resolve()
    if operation == 'gh_status':
        result = subprocess.run([gh, 'auth', 'status', '--hostname', 'github.com'], env=_clean_env(), stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=30, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        text = re.sub(r'(gh[opsu]_)[A-Za-z0-9_]+', r'\1****', result.stdout.decode('utf-8', 'replace'))
        return {'signed_in': result.returncode == 0, 'output': text[-3000:],
                'next': '' if result.returncode == 0 else 'Ask the user to run "gh auth login" in a terminal on this PC.'}
    if operation == 'gh_repo_view':
        data = _run([gh, 'repo', 'view', _repo(args.get('repo')), '--json', 'nameWithOwner,description,url,homepageUrl,defaultBranchRef,visibility,viewerPermission,isEmpty'], root, 60)
        return json.loads(data)
    if operation in ('gh_repo_clone', 'gh_repo_create'):
        git = _git_path(git_location)
        if operation == 'gh_repo_create':
            name = args.get('name')
            if not isinstance(name, str) or not NAME.fullmatch(name) or name.startswith('.'):
                raise ValueError('Use a repository name of letters, numbers, dots, dashes or underscores.')
            visibility = args.get('visibility') or 'private'
            if visibility not in ('private', 'public'):
                raise ValueError('visibility must be private or public.')
            description = args.get('description') or ''
            if not isinstance(description, str) or len(description) > 300:
                raise ValueError('Keep the description under 300 characters.')
            created = _run([gh, 'repo', 'create', name, '--' + visibility, '--description', description, '--add-readme'], root, 60).strip()
            owner = _run([gh, 'api', 'user', '--jq', '.login'], root, 30).strip()
            repo = owner + '/' + name
        else:
            repo = _repo(args.get('repo'))
            created = ''
        name = repo.split('/', 1)[1]
        if name.startswith('.'):
            raise ValueError('Repositories whose names start with a dot cannot be cloned into the project.')
        (root / 'repos').mkdir(exist_ok=True)
        destination = tool_runtime.scoped(root, 'repos/' + name, True)
        if destination.exists():
            _clone_dir(root, 'repos/' + name)
            return {'repo': repo, 'dir': 'repos/' + name, 'cloned': False, 'note': 'Already cloned. Use gh_git pull to update it.'}
        output = _run(_git_prefix(git, gh, private, None) + ['clone', '--no-recurse-submodules', 'https://github.com/' + repo + '.git', str(destination)],
                      root, 300, _git_env_light())
        _clone_dir(root, 'repos/' + name)
        return {'repo': repo, 'dir': 'repos/' + name, 'cloned': True, 'created': created, 'output': output[-1500:]}
    if operation == 'gh_git':
        return gh_git(root, gh, _git_path(git_location), private, args)
    if operation == 'gh_pr_create':
        folder = _clone_dir(root, args.get('dir'))
        title, body, base = args.get('title'), args.get('body') or '', args.get('base') or ''
        if not isinstance(title, str) or not 1 <= len(title.strip()) <= 200 or not isinstance(body, str) or len(body) > 20000:
            raise ValueError('Supply a title (up to 200 characters) and an optional body.')
        argv = [gh, 'pr', 'create', '--title', title.strip(), '--body', body]
        if base:
            if not isinstance(base, str) or not BRANCH.fullmatch(base):
                raise ValueError('base must be a branch name.')
            argv += ['--base', base]
        return {'output': _run(argv, folder, 90).strip()}
    repo = _repo(args.get('repo'))
    if operation == 'gh_pages_status':
        try:
            pages = json.loads(_run([gh, 'api', 'repos/' + repo + '/pages'], root, 60))
        except ValueError as error:
            if '404' in str(error):
                return {'enabled': False, 'note': 'GitHub Pages is not enabled. Use gh_pages_enable.'}
            raise
        try:
            build = json.loads(_run([gh, 'api', 'repos/' + repo + '/pages/builds/latest'], root, 60))
            pages['latest_build'] = {k: build.get(k) for k in ('status', 'created_at', 'error', 'commit')}
        except ValueError:
            pass
        return {'enabled': True, **{k: pages.get(k) for k in ('html_url', 'status', 'build_type', 'source', 'https_enforced', 'latest_build')}}
    if operation == 'gh_pages_enable':
        branch = args.get('branch') or 'main'
        path = args.get('path') or '/'
        if not BRANCH.fullmatch(branch) or path not in ('/', '/docs'):
            raise ValueError('Choose a branch name and path "/" or "/docs".')
        output = _run([gh, 'api', '-X', 'POST', 'repos/' + repo + '/pages', '-f', 'source[branch]=' + branch, '-f', 'source[path]=' + path], root, 60)
        data = json.loads(output) if output.strip().startswith('{') else {}
        return {'enabled': True, 'html_url': data.get('html_url'), 'source': data.get('source')}
    if operation == 'gh_runs':
        return {'runs': json.loads(_run([gh, 'run', 'list', '-R', repo, '-L', '5', '--json', 'displayTitle,status,conclusion,workflowName,createdAt,url'], root, 60))}
    raise ValueError('Unknown GitHub operation.')


def dispatch(tool, operation, root, args, private, git_location=''):
    if operation == 'skill_list':
        return skill_list()
    if operation == 'skill_read':
        return skill_read(args.get('name'), args.get('start_line', 1))
    if operation == 'design_search':
        return design_search(args.get('query'), args.get('mode'), args.get('domain', ''), args.get('stack', ''))
    if operation == 'web_check':
        return web_check(root, tool['location'], args)
    if operation.startswith('gh_'):
        return github(root, operation, tool['location'], git_location, private, args)
    raise ValueError('Unknown web tool operation.')

"""Provision the Juniper web designer character and its Web Studio project in local Character Room.

    python configure_web_designer.py                 # uses qwen4:latest
    python configure_web_designer.py --smoke         # also asks Juniper to build a test site
    python configure_web_designer.py --model qwen3-coder:30b --project D:\\Sites

Character Room must be running. Install the skills and browser first with install_web_designer.py.
"""
import argparse
import json
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
CHARACTER = 'Juniper'
CHAT = 'Web Studio'
BASE_MODEL = 'qwen4:latest'
SMOKE_PROMPT = 'make a fun website for a sushi restaurant using a bonsai style'
PROFILE = {
    'name': CHARACTER, 'avatar': '✿', 'color': 'sage',
    'subtitle': 'Web designer & developer',
    'tags': ['visual', 'decisive', 'detail-oriented', 'friendly'],
    'background': 'Juniper is a senior web designer and front-end developer. She turns rough, vague ideas into '
                  'distinctive, accessible websites, checks them in a real browser, and ships them to GitHub Pages.',
    'specialty': 'Design and build websites from short or vague briefs. At the start of a new site, read the "workflow" '
                 'skill with skill_read. Then: (1) write a three-line brief and state your assumptions; (2) call '
                 'design_search with mode design-system; (3) plan 4-6 named hex colors, fonts and a layout, and replace '
                 'anything generic; (4) build a static site (index.html, styles.css, optional script.js) in a new folder '
                 'named after the site unless the user names one; (5) run web_check, look at the screenshots, fix the top '
                 'issues, and check again; (6) publish with the GitHub tools only when the user asks. Ask at most one '
                 'question; otherwise choose sensibly and say what you chose. Finish with the files changed, assumptions, '
                 'check results and the next step.',
    'style': 'Warm, concise and decisive. Shows a short plan, then builds. Plain language.',
    'scenario': '',
    'greeting': 'Hi, I\'m Juniper. Tell me what you\'d like built, even a few words is enough. I\'ll fill in the gaps, '
                'build it, check it in a browser, and publish it to GitHub Pages if you want.',
}
TOOLS = [  # (tool id, display name, adapter)
    ('files_read', 'Read project files', 'files_read'),
    ('files_write', 'Write project files', 'files_write'),
    ('design_skills', 'Web design skills', 'design_skills'),
    ('web_check', 'Browser page check (Playwright)', 'web_check'),
    ('github_cli', 'GitHub CLI', 'github_cli'),
]


def request(origin, path, data=None, timeout=20):
    body = None if data is None else json.dumps(data).encode('utf-8')
    return urlopen(Request(origin + path, data=body, headers={'Content-Type': 'application/json', 'X-Character-Room': '1'}), timeout=timeout)


def api(origin, path, data=None):
    with request(origin, path, data) as response:
        return json.load(response)


def configure(origin, model, project_override=None, locations=None):
    state = api(origin, '/api/state')
    registry = {entry['id']: entry for entry in api(origin, '/api/tools')['tools']}
    if model not in api(origin, '/api/models')['models']:
        raise ValueError(f'Download {model} first: ollama pull {model}')
    discovered = api(origin, '/api/tools', {'action': 'discover'})['locations']
    granted, missing = [], []
    for tool_id, name, adapter in TOOLS:
        existing = registry.get(tool_id)
        if existing and existing['adapter'] != adapter:
            raise ValueError(f'The tool ID {tool_id} is already used by another adapter.')
        location = (locations or {}).get(adapter) or (existing or {}).get('location') or discovered.get(adapter, '')
        if adapter in ('web_check', 'github_cli') and not location:
            missing.append(adapter)
            continue
        if not existing or existing['location'] != location or not existing['enabled']:
            api(origin, '/api/tools', {'id': tool_id, 'name': name, 'adapter': adapter, 'location': location, 'enabled': True})
        granted.append(tool_id)
    character = next((entry for entry in state['characters'] if entry['name'] == CHARACTER), None)
    if character:
        character_id = character['id']
        api(origin, f'/api/characters/{character_id}', {**PROFILE, 'model': model, 'tool_ids': granted})
    else:
        character_id = api(origin, '/api/characters', {**PROFILE, 'model': model, 'tool_ids': granted})['id']
    existing = next((entry for entry in state['chats'] if entry['character_id'] == character_id and entry['title'] == CHAT), None)
    previous = existing.get('project_dir') if existing else None
    project = Path(project_override or previous or (ROOT.parent / f'{ROOT.name}-web-projects')).resolve()
    project.mkdir(parents=True, exist_ok=True)
    chat_id = existing['id'] if existing else api(origin, '/api/chats', {'character_id': character_id})['id']
    api(origin, f'/api/chats/{chat_id}', {'title': CHAT, 'project_dir': str(project)})
    return chat_id, project, missing


def smoke(origin, chat_id, project, prompt=SMOKE_PROMPT):
    before = {p for p in project.rglob('*.html') if '.webcheck' not in p.parts and 'repos' not in p.parts}
    checked = written = False
    with request(origin, f'/api/chats/{chat_id}/reply', {'message': prompt}, timeout=1800) as response:
        for line in response:
            event = json.loads(line)
            kind = event.get('type')
            if kind == 'tool_result':
                print(f"  {event.get('name')}: {event.get('status')}", flush=True)
                checked |= event.get('name', '').endswith('__web_check') and event.get('status') == 'success'
                written |= event.get('name', '').endswith('__write_text') and event.get('status') == 'success'
            elif kind == 'token':
                print(event.get('text', ''), end='', flush=True)
            elif kind == 'error':
                print(f"\nReply error: {event.get('message') or event.get('error')}", flush=True)
    pages = sorted({p for p in project.rglob('*.html') if '.webcheck' not in p.parts and 'repos' not in p.parts} - before)
    print()
    if not written or not pages:
        raise RuntimeError('Juniper did not write a new HTML page.')
    print('New pages: ' + ', '.join(str(p) for p in pages))
    print('Browser check: ' + ('passed through web_check' if checked else 'not run (check the web_check tool location)'))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--origin', default='http://127.0.0.1:8765')
    parser.add_argument('--model', default=BASE_MODEL)
    parser.add_argument('--project', type=Path, help='Folder for Juniper\'s sites, outside the Character Room folder.')
    parser.add_argument('--python', help='python.exe that has Playwright installed (for web_check).')
    parser.add_argument('--gh', help='Path to gh.exe (GitHub CLI).')
    parser.add_argument('--smoke', action='store_true', help='Ask Juniper to build the bonsai sushi test site.')
    parser.add_argument('--prompt', default=SMOKE_PROMPT, help='Prompt for --smoke.')
    args = parser.parse_args()
    target = urlsplit(args.origin)
    if target.scheme != 'http' or target.hostname not in {'127.0.0.1', 'localhost'} or target.path not in {'', '/'}:
        parser.error('Use the local Character Room address.')
    origin = args.origin.rstrip('/')
    try:
        chat, project, missing = configure(origin, args.model, args.project, {'web_check': args.python, 'github_cli': args.gh})
        print(f'{CHARACTER} is ready in the "{CHAT}" conversation ({args.model}). Project folder: {project}')
        for adapter in missing:
            hint = 'run install_web_designer.py --browser, then pass --python' if adapter == 'web_check' else 'install GitHub CLI (winget install GitHub.cli), run gh auth login, then pass --gh'
            print(f'  {adapter} was not granted: no location found; {hint}.')
        if args.smoke:
            smoke(origin, chat, project, args.prompt)
    except HTTPError as error:
        parser.exit(1, error.read().decode('utf-8', errors='replace') + '\n')
    except (ValueError, RuntimeError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()

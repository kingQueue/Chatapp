import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import test_server as fixture
app = fixture.app
import tool_runtime as runtime
import web_tools

try:
    import playwright  # noqa: F401
    HAS_PLAYWRIGHT = True
except ImportError:
    HAS_PLAYWRIGHT = False


class WebToolTests(unittest.TestCase):
    request = fixture.CharacterRoomTests.request
    chat = fixture.CharacterRoomTests.chat

    def setUp(self):
        fixture.CharacterRoomTests.setUp(self)
        self.folder = tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parents[3] / 'work')
        self.root = Path(self.folder.name) / 'project'
        self.root.mkdir()
        self.person, self.chat_id = self.chat()
        self.request('/api/chats/' + self.chat_id, {'project_dir': str(self.root)})

    def tearDown(self):
        fixture.CharacterRoomTests.tearDown(self)
        self.folder.cleanup()

    def grant(self, *ids):
        c = dict(self.person)
        c['tool_ids'] = list(ids)
        self.request('/api/characters/' + c['id'], c)
        self.person = c

    def dispatch(self, name, args):
        return app.TOOLS.dispatch(self.person['id'], {'id': self.chat_id, 'project_dir': str(self.root)}, name, args)

    def register(self, tool_id, adapter, location):
        app.TOOLS.save_registry({'id': tool_id, 'name': tool_id, 'adapter': adapter, 'location': location, 'enabled': True})

    def fake_gh(self):
        gh = Path(self.folder.name) / 'gh'
        gh.write_text('#!/bin/sh\nexit 1\n')
        gh.chmod(gh.stat().st_mode | stat.S_IEXEC)
        return str(gh)

    def test_skills_are_built_in_and_schemas_have_enums(self):
        self.grant('design_skills')
        names = {s['function']['name']: s['function'] for s in app.TOOLS.schemas(self.person['id'], {'project_dir': str(self.root)})}
        self.assertIn('design_skills__skill_read', names)
        self.assertEqual(names['design_skills__design_search']['parameters']['properties']['mode']['enum'], ['design-system', 'domain', 'stack'])
        listing = self.dispatch('design_skills__skill_list', {})
        self.assertIn('workflow', [s['name'] for s in listing['bundled']])
        page = self.dispatch('design_skills__skill_read', {'name': 'workflow'})
        self.assertIn('design_search', page['content'])
        with self.assertRaises(ValueError):
            self.dispatch('design_skills__skill_read', {'name': '../server'})

    def test_design_search_explains_missing_install(self):
        self.grant('design_skills')
        with patch.object(web_tools, 'UPSTREAM_DIR', Path(self.folder.name) / 'none'):
            with self.assertRaisesRegex(ValueError, 'install_web_designer.py'):
                self.dispatch('design_skills__design_search', {'query': 'sushi restaurant', 'mode': 'design-system'})
            with self.assertRaises(ValueError):
                web_tools.design_search('--help', 'domain', 'ux')

    def test_web_budget_only_for_web_tools(self):
        self.grant('files_read')
        self.assertEqual(app.TOOLS.limits(self.person['id'], {'project_dir': str(self.root)})['cycles'], 6)
        self.grant('files_read', 'design_skills')
        limits = app.TOOLS.limits(self.person['id'], {'project_dir': str(self.root)})
        self.assertGreater(limits['cycles'], 6)
        self.assertGreaterEqual(limits['num_predict'], 8192)

    def test_locations_need_executables(self):
        with self.assertRaises(ValueError):
            self.register('github_cli', 'github_cli', 'gh --version; whoami')
        self.register('design_skills', 'design_skills', '/anything')
        self.assertEqual(next(t for t in app.TOOLS.registry() if t['id'] == 'design_skills')['location'], '')

    @unittest.skipUnless(HAS_PLAYWRIGHT, 'Playwright is not installed')
    def test_web_check_reports_issues_and_screenshots(self):
        import sys
        self.register('web_check', 'web_check', sys.executable)
        self.grant('web_check')
        site = self.root / 'site'
        site.mkdir()
        (site / 'index.html').write_text('<!doctype html><html><head><title>x</title></head><body><h1>Hi</h1>'
                                         '<p style="width:900px;color:#eee">wide</p><img src="gone.png"></body></html>')
        report = self.dispatch('web_check__web_check', {'path': 'site/index.html', 'widths': [390]})
        self.assertTrue(any('horizontal scroll' in issue for issue in report['issues']))
        self.assertTrue(any('alt' in issue for issue in report['issues']))
        self.assertTrue((self.root / report['screenshots'][0]).is_file())
        self.assertEqual(len(web_tools.vision_images(str(self.root), report)), 1)
        with self.assertRaises(ValueError):
            self.dispatch('web_check__web_check', {'path': '../outside.html'})

    @unittest.skipUnless(shutil.which('git'), 'Git is not installed')
    def test_git_flow_in_cloned_repo_without_force_or_escape(self):
        self.register('github_cli', 'github_cli', self.fake_gh())
        self.grant('github_cli')
        origin = Path(self.folder.name) / 'origin.git'
        subprocess.run(['git', 'init', '-q', '--bare', '-b', 'main', str(origin)], check=True)
        (self.root / 'repos').mkdir()
        subprocess.run(['git', 'clone', '-q', str(origin), str(self.root / 'repos' / 'site')], check=True, capture_output=True)
        (self.root / 'repos' / 'site' / 'index.html').write_text('<h1>Sushi</h1>')
        (self.root / 'repos' / 'site' / '.webcheck').mkdir()
        original = web_tools._git_prefix
        with patch.object(web_tools, '_git_prefix', lambda *a: original(*a)[:1] + ['-c', 'protocol.file.allow=always'] + original(*a)[1:]):
            with self.assertRaises(ValueError):
                self.dispatch('github_cli__gh_git', {'dir': 'site', 'action': 'status'})
            with self.assertRaises(ValueError):
                self.dispatch('github_cli__gh_git', {'dir': 'repos/site', 'action': 'stage', 'paths': ['.webcheck/a.png']})
            with self.assertRaises(ValueError):
                self.dispatch('github_cli__gh_git', {'dir': 'repos/site', 'action': 'reset'})
            with self.assertRaises(ValueError):
                self.dispatch('github_cli__gh_git', {'dir': 'repos/site', 'action': 'branch', 'branch': '--force'})
            self.dispatch('github_cli__gh_git', {'dir': 'repos/site', 'action': 'branch', 'branch': 'main'})
            self.dispatch('github_cli__gh_git', {'dir': 'repos/site', 'action': 'stage', 'paths': ['index.html']})
            commit = self.dispatch('github_cli__gh_git', {'dir': 'repos/site', 'action': 'commit', 'message': 'Add sushi page'})
            pushed = self.dispatch('github_cli__gh_git', {'dir': 'repos/site', 'action': 'push'})
        self.assertEqual(pushed['pushed'], 'main')
        self.assertEqual(pushed['commit'], commit['commit'])
        log = subprocess.run(['git', '--git-dir', str(origin), 'log', '--format=%s', 'main'], capture_output=True, text=True).stdout
        self.assertIn('Add sushi page', log)
        # The file tools still cannot touch Git metadata inside the clone.
        self.grant('github_cli', 'files_read')
        with self.assertRaises(ValueError):
            self.dispatch('files_read__read_text', {'path': 'repos/site/.git/config'})

    def test_repo_names_are_validated(self):
        self.register('github_cli', 'github_cli', self.fake_gh())
        self.grant('github_cli')
        for bad in ('owner', 'owner/repo; rm -rf /', '../x/y', '-o/x'):
            with self.assertRaises(ValueError):
                self.dispatch('github_cli__gh_repo_view', {'repo': bad})
        status = self.dispatch('github_cli__gh_status', {})
        self.assertFalse(status['signed_in'])


if __name__ == '__main__':
    unittest.main()

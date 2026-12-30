"""Exercise the weekly Tstack path with local Git remotes and a fake gh."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
TEXT = '---\nname: alpha\ndescription: Fixture\n---\n\nIntro\n\nOld\n\nEnd\n'
LOCAL = TEXT.replace('Fixture', 'Adapted\nmetadata:\n  hermes:\n    tags: ["review"]') + '\nLocal policy\n'


class Tstack(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.source = self.base / 'source'
        self.root = self.base / 'local'
        self.output = self.base / 'output'
        self.env = dict(PATH=f"{self.base}:{os.environ['PATH']}", HOME=str(self.base),
                        GIT_CONFIG_NOSYSTEM='1', GIT_ALLOW_PROTOCOL='file', GITHUB_OUTPUT=str(self.output),
                        GIT_CONFIG_COUNT='1', GIT_CONFIG_KEY_0=f'url.{self.source}.insteadOf',
                        GIT_CONFIG_VALUE_0='https://github.com/t3dotgg/tstack')
        for repo in self.source, self.root:
            repo.mkdir()
            self.git(repo, 'init', '-b', 'main')
            self.git(repo, 'config', 'user.name', 'Fixture')
            self.git(repo, 'config', 'user.email', 'fixture@example.invalid')
        self.incoming = self.source / 'skills/alpha/SKILL.md'
        self.incoming.parent.mkdir(parents=True)
        self.incoming.write_text(TEXT)
        (self.source / 'LICENSE').write_text('MIT')
        self.pin = self.commit(self.source)
        self.local = self.root / 'skills/tstack/alpha/SKILL.md'
        self.local.parent.mkdir(parents=True)
        self.local.write_text(LOCAL)
        shutil.copytree(ROOT / 'scripts', self.root / 'scripts', ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copy2(ROOT / 'LICENSES.md', self.root)
        self.manifest = self.root / 'sources.json'
        self.sources = json.loads((ROOT / 'sources.json').read_text())
        self.sources['tstack'].update(selected=['alpha'], revision=self.pin)
        self.sources['tstack'].pop('skill_revisions', None)
        self.manifest.write_text(json.dumps(self.sources, indent=2) + '\n')
        self.commit(self.root)

    def git(self, repo, *args):
        return subprocess.check_output(['git', *args], cwd=repo, env=self.env, text=True).strip()

    def commit(self, repo):
        self.git(repo, 'add', '.')
        self.git(repo, 'commit', '-qm', 'fixture')
        return self.git(repo, 'rev-parse', 'HEAD')

    def sync(self, problem=None):
        self.output.write_text('')
        result = subprocess.run([sys.executable, '-B', 'scripts/sync_tstack.py'], cwd=self.root,
                                env=self.env, capture_output=True, text=True)
        if problem:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(problem, result.stderr)
            self.assertEqual(self.git(self.root, 'status', '--porcelain'), '')
            self.assertEqual(self.output.read_text(), '')
        else:
            self.assertEqual(result.returncode, 0, result.stderr)
        return self.output.read_text()

    def test_clean_repeat_and_unrelated_drift(self):
        self.assertEqual(self.sync(), '')
        self.incoming.write_text(TEXT.replace('Old', 'New'))
        head = self.commit(self.source)
        trace = self.base / 'trace'
        self.env['GIT_TRACE'] = str(trace)
        self.assertEqual(self.sync(), f'revision={head}\n')
        self.assertNotIn('git maintenance run', trace.read_text())
        self.assertEqual(self.local.read_text(), LOCAL.replace('Old', 'New'))
        self.assertEqual(json.loads(self.manifest.read_text())['tstack']['revision'], head)
        self.commit(self.root)
        (self.source / 'skills/other').mkdir()
        (self.source / 'skills/other/SKILL.md').write_text('not selected')
        self.commit(self.source)
        self.assertEqual(self.sync(), '')
        self.assertEqual(self.git(self.root, 'status', '--porcelain'), '')

    def test_overrides_keep_unselected_drift_visible(self):
        (self.source / 'skills/other.md').write_text('unrelated')
        for word in ('First', 'Second'):
            self.incoming.write_text(TEXT.replace('Old', word))
            head = self.commit(self.source)
            self.assertEqual(self.sync(), f'revision={head}\n')
            spec = json.loads(self.manifest.read_text())['tstack']
            self.assertEqual(spec['revision'], self.pin)
            self.assertEqual(spec['skill_revisions'], {'alpha': head})
            self.assertEqual(self.local.read_text(), LOCAL.replace('Old', word))
            self.commit(self.root)

    def test_dirty_and_conflicting_edits(self):
        self.local.write_text(LOCAL.replace('Old', 'Human'))
        self.incoming.write_text(TEXT.replace('Old', 'Upstream'))
        self.commit(self.source)
        self.assertIn('Dirty sync scope', subprocess.run(
            [sys.executable, '-B', 'scripts/sync_tstack.py'], cwd=self.root, env=self.env,
            capture_output=True, text=True).stderr)
        self.assertIn('Human', self.local.read_text())
        self.commit(self.root)
        self.sync('merge conflict')

    def test_manual_review_leaves_catalog_and_pins_untouched(self):
        for path, data, reason in [
            ('skills/alpha/helper', b'#!/bin/sh\nexit 0', 'support file'),
            ('LICENSE', b'changed', 'LICENSE changed'),
            ('skills/alpha/SKILL.md', TEXT.replace('Old', '\0').encode(), 'binary'),
            ('skills/alpha/SKILL.md', TEXT.replace('alpha', 'beta').encode(), 'frontmatter'),
            ('skills/alpha/SKILL.md', TEXT.replace('Old', '[bad](missing.md)').encode(), 'Broken reference'),
        ]:
            with self.subTest(reason=reason):
                self.git(self.source, 'reset', '--hard', self.pin)
                (self.source / path).write_bytes(data)
                self.commit(self.source)
                self.sync(reason)
        self.incoming.unlink()
        self.incoming.symlink_to('../../LICENSE')
        self.commit(self.source)
        self.sync('Unsupported upstream entry')

    def test_one_pr_and_no_overwrite_even_for_fast_forward(self):
        remote = self.base / 'remote'
        self.git(self.root, 'clone', '-q', '--bare', '.', str(remote))
        self.git(self.root, 'remote', 'add', 'origin', str(remote))
        self.incoming.write_text(TEXT.replace('Old', 'New'))
        head = self.commit(self.source)
        self.sync()
        branch = 'automation/tstack-' + head
        stub = self.base / 'gh'
        stub.write_text('#!/bin/sh\nif [ "$2" = --paginate ]; then echo "$EXISTING"; else echo PR >> "$HOME/log"; fi\n')
        stub.chmod(0o755)

        def publish(existing=''):
            return subprocess.run(['bash', 'scripts/open_tstack_pr.sh'], cwd=self.root,
                                  env=dict(self.env, TSTACK_REVISION=head, EXISTING=existing),
                                  capture_output=True, text=True)

        self.git(remote, 'branch', branch, 'main')
        self.assertNotEqual(publish().returncode, 0)
        self.assertEqual(self.git(remote, 'rev-parse', branch), self.git(remote, 'rev-parse', 'main'))
        self.git(remote, 'branch', '-D', branch)
        self.git(self.root, 'reset', '--soft', 'HEAD^')
        result = publish()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.git(remote, 'rev-parse', branch), self.git(self.root, 'rev-parse', 'HEAD'))
        self.assertEqual(publish('42 open automation/tstack-older').returncode, 0)
        self.assertEqual(publish(f'43 closed {branch}').returncode, 0)
        self.assertEqual((self.base / 'log').read_text(), 'PR\n')

import importlib.util
import json
import os
import re
import subprocess
import textwrap
from pathlib import Path
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('downstream', ROOT / '.github/scripts/dispatch-tests.py')
pipeline = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pipeline)


class DownstreamTests(unittest.TestCase):
    def test_readme_render_step_does_not_dirty_script_permissions(self):
        workflow = (ROOT / '.github/workflows/sync-test-results.yml').read_text()
        step = re.search(r'- name: Update README Table\n        run: \|\n(.*?)(?=\n      - name:)', workflow, re.S).group(1)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            scripts = root / '.github/scripts'
            scripts.mkdir(parents=True)
            for name in ['update-readme-table.sh', 'render-results.py']:
                (scripts / name).write_text((ROOT / '.github/scripts' / name).read_text())
            (root / '.github/workflows').mkdir()
            (root / 'README.md').write_text('# Samples\n')
            subprocess.run(['bash', '-e', '-c', textwrap.dedent(step)], cwd=root, check=True)
            self.assertFalse((scripts / 'update-readme-table.sh').stat().st_mode & 0o111)
            self.assertIn('TEST_RESULTS_START', (root / 'README.md').read_text())

    def test_source_updates_use_the_same_deduplicated_dispatch_path(self):
        kind = 'ccs' if (ROOT / 'projects').is_dir() else 'stm32'
        template = (ROOT / f'.github/templates/test-{kind}-template.yml').read_text()
        self.assertNotIn('\n  push:', template)
        workflow = (ROOT / '.github/workflows/sync-test-workflows.yml').read_text()
        push_paths = workflow.split('\n  push:', 1)[1].split('\nconcurrency:', 1)[0]
        self.assertIn('projects/**' if kind == 'ccs' else 'f103c8t6_project/**', push_paths)
        self.assertIn('.github/scripts/**', push_paths)
        self.assertIn('.github/templates/', push_paths)
        dispatch_step = workflow.split('- name: Dispatch unverified Action and image revisions', 1)[1]
        self.assertIn('GH_TOKEN: ${{ secrets.PAT_TOKEN }}', dispatch_step)

    def test_dispatch_skips_known_revision_and_requests_changed_revision(self):
        known = {'workflow_runs': [{'display_title': 'Verify 1.2.3 old-key'}]}
        with patch.dict(os.environ, GITHUB_REPOSITORY='owner/repo'), \
                patch.object(pipeline, 'current_revision', side_effect=[('old-key', 'sha', 'digest'), ('new-key', 'sha', 'digest')]), \
                patch.object(pipeline, 'command', side_effect=[json.dumps([known]), json.dumps([known]), '']) as command, \
                redirect_stdout(StringIO()):
            pipeline.dispatch('stm32', ['1.2.3', '1.2.4'])
        self.assertEqual(command.call_count, 3)
        self.assertEqual(command.call_args.args, ('gh', 'workflow', 'run', 'test-stm32-v1.2.4.yml',
                         '--repo', 'owner/repo', '--ref', 'main', '-f', 'validation_key=new-key'))

    def test_prepare_renders_new_and_existing_workflows_idempotently(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / '.github/templates').mkdir(parents=True)
            workflows = root / '.github/workflows'
            workflows.mkdir()
            (root / '.github/templates/test-stm32-template.yml').write_text('name: Test {{VERSION}}\ntimeout-minutes: 45\n')
            (workflows / 'test-stm32-v1.2.3.yml').write_text('old generated content')
            (workflows / 'sync.yml').write_text('preserve')
            previous = Path.cwd()
            try:
                os.chdir(root)
                pipeline.prepare('stm32', ['1.2.3', '1.2.4'])
                first = {p.name: p.read_text() for p in workflows.iterdir()}
                self.assertEqual(first['test-stm32-v1.2.4.yml'], 'name: Test 1.2.4\ntimeout-minutes: 45\n')
                self.assertEqual(first['test-stm32-v1.2.3.yml'], 'name: Test 1.2.3\ntimeout-minutes: 45\n')
                self.assertEqual(first['sync.yml'], 'preserve')
                pipeline.prepare('stm32', ['1.2.3', '1.2.4'])
                self.assertEqual(first, {p.name: p.read_text() for p in workflows.iterdir()})
                with self.assertRaises(ValueError):
                    pipeline.prepare('stm32', ['1.2.5', '../invalid'])
                self.assertFalse((workflows / 'test-stm32-v1.2.5.yml').exists())
            finally:
                os.chdir(previous)

    def test_registry_rate_limit_recovers_before_computing_revision(self):
        from urllib.error import HTTPError
        response = StringIO(json.dumps({'digest': 'sha256:' + '1' * 64}))
        limited = HTTPError('https://hub.docker.com/', 429, 'Too Many Requests', {}, None)
        with patch.object(pipeline, 'action_commit', return_value='a' * 40), \
                patch.object(pipeline, 'command', return_value='tree'), \
                patch.object(pipeline, 'urlopen', side_effect=[limited, limited, response]) as request, \
                patch('time.sleep') as sleep:
            key, sha, digest = pipeline.current_revision('stm32', '1.2.3')
        self.assertEqual(key, pipeline.validation_key(sha, digest, 'tree\ntree\ntree'))
        self.assertEqual(request.call_count, 3)
        self.assertEqual(sleep.call_count, 2)

    def test_registry_retry_is_bounded_and_does_not_retry_auth_or_missing_tags(self):
        from urllib.error import HTTPError
        for status, attempts in [(429, 3), (401, 1), (403, 1), (404, 1)]:
            with self.subTest(status=status), \
                    patch.object(pipeline, 'action_commit', return_value='a' * 40), \
                    patch.object(pipeline, 'urlopen', side_effect=HTTPError('https://hub.docker.com/', status, 'Rejected', {}, None)) as request, \
                    patch('time.sleep') as sleep:
                with self.assertRaises(HTTPError):
                    pipeline.current_revision('stm32', '1.2.3')
                self.assertEqual(request.call_count, attempts)
                self.assertEqual(sleep.call_count, attempts - 1)

    def test_registry_failure_prevents_dispatch_and_fails_the_run(self):
        with patch.dict(os.environ, GITHUB_REPOSITORY='owner/repo'), \
                patch.object(pipeline, 'current_revision', side_effect=OSError('registry unavailable')), \
                patch.object(pipeline, 'command') as command, redirect_stdout(StringIO()):
            with self.assertRaisesRegex(RuntimeError, '1.2.3'):
                pipeline.dispatch('stm32', ['1.2.3'])
        command.assert_not_called()

    def test_annotated_action_tag_is_peeled_to_the_commit(self):
        with patch.object(pipeline, 'api', side_effect=[{'object': {'type': 'tag', 'sha': 'tag-object'}},
                                                       {'object': {'type': 'commit', 'sha': 'a' * 40}}]):
            self.assertEqual(pipeline.action_commit('owner/action', '1.2.3'), 'a' * 40)

    def test_new_major_needs_a_validated_project_baseline(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, 'baseline'):
                pipeline.ensure_project('22.0.0.00001', Path(tmp))
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_new_running_validation_does_not_reuse_an_old_success(self):
        spec = importlib.util.spec_from_file_location('results', ROOT / '.github/scripts/test_results.py')
        results = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(results)
        run = dict(databaseId=23, headSha='new', headBranch='main', event='workflow_dispatch',
                   status='in_progress', conclusion=None, updatedAt='2026-12-15T00:00:00Z')
        detail = dict(run_attempt=1, head_sha='new', head_branch='main', event='workflow_dispatch', status='in_progress')
        with tempfile.TemporaryDirectory() as tmp:
            previous = Path.cwd()
            try:
                os.chdir(tmp)
                Path('.github/workflows').mkdir(parents=True)
                Path('.github/workflows/test-ccs-v21.1.0.00012.yml').write_text('')
                with patch.dict(os.environ, GITHUB_REPOSITORY='owner/repo'), patch.object(results, 'gh', side_effect=[json.dumps([run]), json.dumps(detail)]):
                    results.collect('ccs')
                record = json.loads(Path('.github/test-results/21.1.0.00012.json').read_text())
                self.assertEqual(record['status'], 'pending')
                self.assertEqual(record['run_id'], '23')
            finally:
                os.chdir(previous)

    def test_same_version_redeployment_changes_validation_key(self):
        first = pipeline.validation_key('a' * 40, 'sha256:' + '1' * 64, 'tree')
        self.assertEqual(first, pipeline.validation_key('a' * 40, 'sha256:' + '1' * 64, 'tree'))
        self.assertNotEqual(first, pipeline.validation_key('b' * 40, 'sha256:' + '1' * 64, 'tree'))
        self.assertNotEqual(first, pipeline.validation_key('a' * 40, 'sha256:' + '2' * 64, 'tree'))

    def test_repeated_notification_does_not_dispatch_again(self):
        title = 'Verify 1.2.3 abc123'
        for status in ['queued', 'in_progress', 'completed']:
            self.assertFalse(pipeline.needs_run([{'display_title': title, 'status': status}], title))
        self.assertTrue(pipeline.needs_run([{'display_title': 'different'}], title))

    def test_project_creation_preserves_existing_and_uses_compatible_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / 'f28335_v21.0.1.00010'
            source.mkdir()
            (source / '.project').write_text('<name>f28335_v21.0.1.00010</name>')
            (source / '.cproject').write_text('f28335_v21.0.1.00010')
            (source / '.ccsproject').write_text('compiler metadata')
            (source / 'main.c').write_text('int main(void) {}')
            (source / '28335_RAM_lnk.cmd').write_text('MEMORY {}')
            pipeline.ensure_project('21.1.0.00012', root)
            target = root / 'f28335_v21.1.0.00012'
            self.assertEqual((target / '.project').read_text(), '<name>f28335_v21.1.0.00012</name>')
            (target / 'main.c').write_text('user code')
            pipeline.ensure_project('21.1.0.00012', root)
            self.assertEqual((target / 'main.c').read_text(), 'user code')

    def test_invalid_versions_rejected_before_paths_or_network(self):
        for value in ['../x', '1.2.3;exit', 'latest', '']:
            with self.assertRaises(ValueError):
                pipeline.version_number(value)


if __name__ == '__main__':
    unittest.main()

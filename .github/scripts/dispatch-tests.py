#!/usr/bin/env python3
"""Prepare missing samples and validate each distinct Action/image/sample revision."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time
from urllib.error import HTTPError
from urllib.request import urlopen


def version_number(value):
    if not re.fullmatch(r'[0-9]+(?:\.[0-9]+){2,3}', value):
        raise ValueError('Invalid toolchain version')
    return tuple(map(int, value.split('.')))


def validation_key(action_sha, digest, sample_tree):
    if not re.fullmatch(r'[0-9a-f]{40}', action_sha) or not re.fullmatch(r'sha256:[0-9a-f]{64}', digest):
        raise ValueError('Unverified Action revision or image digest')
    return hashlib.sha256(f'{action_sha}\n{digest}\n{sample_tree}'.encode()).hexdigest()[:24]


def needs_run(runs, title):
    return not any(run.get('display_title') == title for run in runs)


def ensure_project(version, root=Path('projects')):
    number = version_number(version)
    destination = root / f'f28335_v{version}'
    if destination.exists():
        return
    candidates = [p for p in root.glob('f28335_v*')
                  if version_number(p.name.removeprefix('f28335_v'))[0] == number[0]]
    if not candidates:
        raise ValueError(f'No checked-in CCS {number[0]} project baseline; add a validated baseline for this major version')
    source = max(candidates, key=lambda p: version_number(p.name.removeprefix('f28335_v')))
    files = ['.project', '.cproject', '.ccsproject', 'main.c', '28335_RAM_lnk.cmd']
    contents = {name: (source / name).read_text().replace(source.name, destination.name) for name in files}
    destination.mkdir()
    for name, content in contents.items():
        (destination / name).write_text(content)


def prepare(kind, versions):
    for version in versions:
        version_number(version)
    if kind == 'ccs':
        for version in versions:
            ensure_project(version)
    template = Path(f'.github/templates/test-{kind}-template.yml').read_text()
    for version in versions:
        Path(f'.github/workflows/test-{kind}-v{version}.yml').write_text(
            template.replace('{{VERSION}}', version))


def command(*args):
    return subprocess.check_output(args, text=True).strip()


def api(path):
    return json.loads(command('gh', 'api', path))


def action_commit(repository, version):
    obj = api(f'repos/{repository}/git/ref/tags/v{version}')['object']
    while obj['type'] == 'tag':
        obj = api(f'repos/{repository}/git/tags/{obj["sha"]}')['object']
    if obj['type'] != 'commit':
        raise ValueError('Action tag does not resolve to a commit')
    return obj['sha']


def current_revision(kind, version):
    action = 'action-ccstudio-ide' if kind == 'ccs' else 'action-stm32-cmake'
    image = 'ccstudio-ide' if kind == 'ccs' else 'stm32-cmake'
    version_number(version)
    sha = action_commit('uoohyo/' + action, version)
    for attempt in range(3):
        try:
            with urlopen(f'https://hub.docker.com/v2/repositories/uoohyo/{image}/tags/{version}', timeout=30) as response:
                digest = json.load(response)['digest']
            break
        except HTTPError as error:
            if error.code != 429 or attempt == 2:
                raise
            time.sleep(5 * (attempt + 1))
    project = f'projects/f28335_v{version}' if kind == 'ccs' else 'f103c8t6_project'
    tree = '\n'.join(command('git', 'rev-parse', 'HEAD:' + path) for path in
                     [project, '.github/templates', '.github/scripts'])
    return validation_key(sha, digest, tree), sha, digest


def dispatch(kind, versions):
    repository = os.environ['GITHUB_REPOSITORY']
    failures = []
    for version in versions:
        try:
            key, sha, digest = current_revision(kind, version)
            title = f'Verify {version} {key}'
            workflow = f'test-{kind}-v{version}.yml'
            pages = json.loads(command('gh', 'api', '--paginate', '--slurp',
                               f'repos/{repository}/actions/workflows/{workflow}/runs?branch=main&event=workflow_dispatch&per_page=100'))
            runs = [run for page in pages for run in page['workflow_runs']]
            if not needs_run(runs, title):
                print(f'{version}: validation already requested for {key}')
                continue
            command('gh', 'workflow', 'run', workflow, '--repo', repository, '--ref', 'main',
                    '-f', 'validation_key=' + key)
            print(f'{version}: validation requested for Action {sha}, image {digest}; results pending')
        except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
            failures.append(version)
            print(f'::error::{version}: downstream validation request failed ({type(error).__name__})')
    if failures:
        raise RuntimeError('Failed validation requests: ' + ', '.join(failures))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['prepare', 'dispatch', 'verify'])
    parser.add_argument('kind', choices=['ccs', 'stm32'])
    parser.add_argument('versions_file')
    args = parser.parse_args()
    if args.command == 'verify':
        expected = os.environ.get('VALIDATION_KEY', '')
        if expected and current_revision(args.kind, args.versions_file)[0] != expected:
            raise SystemExit('Action/image/sample revision changed; this run cannot verify the requested release')
        raise SystemExit(0)
    versions = Path(args.versions_file).read_text().splitlines()
    for version in versions:
        version_number(version)
    if args.command == 'prepare':
        prepare(args.kind, versions)
    elif args.command == 'dispatch':
        dispatch(args.kind, versions)

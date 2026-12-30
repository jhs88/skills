#!/usr/bin/env python3
"""Propose selected Tstack text changes in a clean checkout. Never publish or install."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from check_adapted_updates import license_entry, upstream
from sync_mattpocock import ROOT, clean, git, load_sources, regular
from validate_adaptations import validate

REPOSITORY = 'https://github.com/t3dotgg/tstack'


def merge(repo, local, before, after):
    """Use Git's text merge, never upstream attributes, hooks or merge drivers."""
    base, incoming = repo / 'base.md', repo / 'incoming.md'
    for path, oid in ((base, before), (incoming, after)):
        if int(git('cat-file', '-s', oid, cwd=repo)) > 256 * 1024:
            raise ValueError('oversized skill')
        data = subprocess.run(['git', 'cat-file', 'blob', oid], cwd=repo, check=True,
                              capture_output=True, timeout=30).stdout
        data.decode('utf-8')
        if b'\0' in data or re.search(rb'^(<<<<<<<|=======|>>>>>>>)', data, re.M):
            raise ValueError('binary content or conflict markers')
        path.write_bytes(data)

    def header(path):
        front, separator, body = regular(path).partition(b'\n---\n')
        if not front.startswith(b'---\n') or not separator or not body.strip():
            raise ValueError('malformed or empty skill')
        return front

    if header(base) != header(incoming):
        raise ValueError('upstream frontmatter changed')
    original = header(local)
    result = subprocess.run(['git', 'merge-file', local, base, incoming], cwd=repo,
                            capture_output=True, timeout=30)
    if result.returncode:
        raise ValueError('three-way merge conflict or merge failure')
    if header(local) != original:
        raise ValueError('local frontmatter changed')


def reconcile(root=ROOT):
    sources = load_sources(root / 'sources.json')
    spec = sources['tstack']
    if (spec['repository'], spec['path'], spec['license']) != (REPOSITORY, 'skills', 'LICENSE'):
        raise ValueError('Unexpected Tstack source')
    clean(root, spec)
    validate(root, 'tstack')
    dest = spec['destination']
    with upstream(spec) as (repo, head, old, new), tempfile.TemporaryDirectory() as temp:
        print(f"{REPOSITORY}/compare/{spec['revision']}...{head}")
        pins = spec.get('skill_revisions', {})
        if len({license_entry(repo, rev, spec) for rev in {head, spec['revision'], *pins.values()}}) != 1:
            raise ValueError('LICENSE changed; review LICENSES.md before advancing pins')
        changes = {p for p in old.keys() | new.keys() if old.get(p) != new.get(p)}
        selected = sorted(p for p in changes if p.split('/')[0] in spec['selected'])
        if not selected:
            print('Selected Tstack skills unchanged.')
            return

        stage = Path(temp)
        shutil.copytree(root / dest, stage / dest, symlinks=True)
        shutil.copyfile(root / 'LICENSES.md', stage / 'LICENSES.md')
        problems = []
        for path in selected:
            skill = path.split('/')[0]
            try:
                if (path != f'{skill}/SKILL.md' or path not in old or path not in new
                        or old[path][0] != '100644' or new[path][0] != '100644'):
                    raise ValueError('support file, addition, removal or mode change')
                if skill == 'catch-up':
                    raise ValueError('preserve the read-only catch-up policy manually')
                merge(repo, stage / dest / path, old[path][1], new[path][1])
            except ValueError as error:
                problems.append(f"{path!r} from {pins.get(skill, spec['revision'])}: {error}")
        if problems:
            raise ValueError('; '.join(problems))

        if changes == set(selected):
            spec['revision'] = head
            spec.pop('skill_revisions', None)
        else:
            # Keep unrelated upstream changes visible to the collection checker.
            spec.setdefault('skill_revisions', {}).update({p.split('/')[0]: head for p in selected})
        (stage / 'sources.json').write_text(json.dumps(sources, indent=2) + '\n')
        validate(stage, 'tstack')

        clean(root, spec)
        for path in selected:
            shutil.copyfile(stage / dest / path, root / dest / path)
        shutil.copyfile(stage / 'sources.json', root / 'sources.json')
        print('Reconciled:', ', '.join(selected))
        return head


if __name__ == '__main__':
    try:
        revision = reconcile()
        if revision and 'GITHUB_OUTPUT' in os.environ:
            with open(os.environ['GITHUB_OUTPUT'], 'a') as output:
                print(f'revision={revision}', file=output)
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        # Keep remote filenames and link text on one inert log line.
        detail = ascii(str(error)).replace('##[', '# #[').replace('::', ': :')
        raise SystemExit(f'Tstack needs manual review (docs/maintenance.md): {detail}')

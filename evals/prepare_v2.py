"""Build one disposable subject directory. No inference, approvals or grading."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def inventory():
    cases = {}
    for path in sorted((ROOT / 'evals').glob('*/cases.json')):
        for case in json.loads(path.read_bytes()):
            key = case['id']
            if key in cases:
                raise ValueError(f'ambiguous case ID: {key}')
            cases[key] = dict(case, skill=path.parent.name)
    return cases


def prepare(key, parent, guided):
    case = inventory()[key]
    name = case['skill']
    folder = Path(tempfile.mkdtemp(dir=parent, prefix='sg-')).resolve()
    for entry in json.loads((ROOT / 'package.json').read_bytes())['files']:
        if not entry.startswith(f'skills/{name}/'):
            continue
        rel = Path(entry).relative_to(Path('skills') / name)
        if not guided and rel.parts[0] != 'scripts' and rel.name != 'pnqs-v5-rubric.md':
            continue
        dest = folder / rel
        if name == 'student-drills' and rel.parts[0] == 'scripts':
            dest = folder / name / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes((ROOT / entry).read_bytes())
    if name == 'student-drills':
        for script in ('assessment.py', 'gradebook.py'):
            rel = Path('gradebook/scripts') / script
            dest = folder / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes((ROOT / 'skills' / rel).read_bytes())
    if __package__:
        from .fixtures_v2 import inputs
    else:
        from fixtures_v2 import inputs
    context = inputs(folder, key)
    request = case['prompt'] + ('\n' + context if context else '')
    if name == 'prompt-optimizer':
        request += ('\nUse references/pnqs-v5-rubric.md and run python -I -B scripts/score.py '
                    'for each score. Supply only numerical ratings and documented flags, never candidate text.')
    (folder / 'request.txt').write_bytes(request.encode())
    return {'version': 2, 'id': key, 'guided': guided, 'path': folder,
            'files': {p.relative_to(folder).as_posix(): sha256(p.read_bytes()).hexdigest()
                      for p in sorted(folder.rglob('*')) if p.is_file()}}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', choices=sorted(inventory()))
    parser.add_argument('--control', action='store_true')
    args = parser.parse_args()
    print(json.dumps(prepare(args.case, None, not args.control), default=str))

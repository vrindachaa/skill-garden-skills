"""Versioned per-course assessment policy. No profile or network access."""
import hashlib
import json
import math
import re
from fractions import Fraction

DEFAULT: dict = {
    "version": 1,
    "bands": {"A": [4, 3.5], "B": [3, 2.5], "C": [2, 1.5], "F": [0, 0]},
    "pass_band": "C", "must_pass_weight": 2, "weights": {},
    "max_attempts": 3, "repeat_limit": 2,
}


def number(x):
    return type(x) in (int, float) and math.isfinite(x)


def validate(p):
    if not isinstance(p, dict) or set(p) != set(DEFAULT) or type(p['version']) is not int or p['version'] != 1:
        raise ValueError('expected the complete version 1 policy')
    bands = p['bands']
    if not isinstance(bands, dict) or len(bands) < 2 or p['pass_band'] not in bands:
        raise ValueError('define at least two bands and a valid pass_band')
    for label, pair in bands.items():
        if (not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*', label) or label == 'I'
                or not isinstance(pair, list) or len(pair) != 2 or not all(map(number, pair))):
            raise ValueError('expected label: [points, inclusive lower threshold]; I is reserved')
    floor = None
    for label, (points, threshold) in sorted(bands.items(), key=lambda item: item[1][1]):
        if threshold > points or (floor is not None and floor >= threshold):
            raise ValueError('each point value must fall inside its own distinct band')
        if floor is None and (threshold != points or label == p['pass_band']):
            raise ValueError('lowest band must fail and start at its point value')
        floor = points
    if not isinstance(p['weights'], dict) or any(not key.strip() for key in p['weights']):
        raise ValueError('weights must map criterion IDs to positive numbers')
    if not all(number(x) and x > 0 for x in [p['must_pass_weight'], *p['weights'].values()]):
        raise ValueError('weights must be finite and positive')
    for key in ('max_attempts', 'repeat_limit'):
        if type(p[key]) is not int or p[key] < 1:
            raise ValueError(f'{key} must be a positive integer')
    return p


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def signed(course):
    raw = (course / 'assessment-policy.json').read_bytes()
    sha = digest(raw)
    signoff = (course / 'SIGNOFF.md').read_text(encoding='utf-8')
    if re.findall(r'^Policy SHA-256: (.+)$', signoff, re.M) != [sha]:
        raise ValueError('missing or changed policy digest in SIGNOFF.md')
    return validate(json.loads(raw)), sha


def signed_rubric(course, exam):
    """Return the signed rubric bytes' digest; fail closed on absent, malformed or drifted entries."""
    name = f'rubrics/{exam}.md'
    signoff = (course / 'SIGNOFF.md').read_text(encoding='utf-8')
    entries = re.findall(r'^Rubric SHA-256:(.*)$', signoff, re.M)
    if not entries:
        raise ValueError('missing signed rubric digest in SIGNOFF.md')
    parsed = {}
    for entry in entries:
        match = re.fullmatch(r' (rubrics/[A-Za-z0-9_-]+\.md) ([0-9a-f]{64})', entry)
        if not match or match.group(1) in parsed:
            raise ValueError('malformed or duplicate rubric digest in SIGNOFF.md')
        parsed[match.group(1)] = match.group(2)
    if name not in parsed:
        raise ValueError(f'missing signed rubric digest for {name}')
    path = course / name
    if not path.resolve().is_relative_to(course.resolve() / 'rubrics'):
        raise ValueError('rubric outside course')
    actual = digest(path.read_bytes())
    if actual != parsed[name]:
        raise ValueError(f'rubric digest drift: {name}')
    return actual


def passing(p, grade):
    bands = p['bands']
    return grade in bands and bands[grade][0] >= bands[p['pass_band']][0]


def band(p, mean):
    return max((g for g, pair in p['bands'].items() if mean >= Fraction(str(pair[1]))),
               key=lambda g: p['bands'][g][0])


def rollup(p, scores, required):
    validate(p)
    if (not isinstance(scores, dict) or not scores or not set(required) <= scores.keys()
            or any(not k.strip() or g not in p['bands'] for k, g in scores.items())):
        raise ValueError('supply all criteria, valid bands and known must-pass IDs')
    if any(not passing(p, scores[k]) for k in required):
        return min(p['bands'], key=lambda g: p['bands'][g][0])
    total = weight = 0
    for k, grade in scores.items():
        w = Fraction(str(p['weights'].get(k, 1)))
        if k in required:
            w *= Fraction(str(p['must_pass_weight']))
        total += w * Fraction(str(p['bands'][grade][0]))
        weight += w
    return band(p, total / weight)

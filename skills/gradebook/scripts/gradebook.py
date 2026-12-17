#!/usr/bin/env python3
"""Training gradebook — durable record of what was taught and what stuck.

Store: training/gradebook.json  (override with --root)
stdlib only. Atomic writes. Never hand-edit the JSON.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import re
from fractions import Fraction
import assessment as policy
from pathlib import Path

DEFAULT_ROOT = Path("training")

EVENTS = (
    "placement", "enrolled", "signoff", "baseline", "formative", "attempt",
    "eval", "retention", "graduated", "escalated", "rubric-fault", "withdrawn",
)
# Events whose letter grades count toward the attempt GPA.
GRADED_EVENTS = ("baseline", "attempt", "eval", "retention")
def packet(root, name):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*', name):
        raise ValueError('course must be a directory name, not a path')
    return root / 'courses' / name


def cmd_policy(a):
    course = packet(Path(a.root), a.course)
    target = course / 'assessment-policy.json'
    if not target.exists():
        if (course / 'SIGNOFF.md').exists():
            raise ValueError('cannot regenerate policy after sign-off')
        course.mkdir(parents=True, exist_ok=True)
        with target.open('x', encoding='utf-8') as f:
            json.dump(policy.DEFAULT, f, indent=2)
    raw = target.read_bytes()
    policy.validate(json.loads(raw))
    if (course / 'SIGNOFF.md').exists():
        policy.signed(course)
    print('Policy SHA-256:', policy.digest(raw))
    return 0


def now() -> str:
    return dt.datetime.now().isoformat(timespec="seconds")


def gb_path(root: Path) -> Path:
    return root / "gradebook.json"


def load(root: Path) -> dict:
    p = gb_path(root)
    if not p.exists():
        return {"version": 1, "created": now(), "events": []}
    return json.loads(p.read_text(encoding="utf-8"))


def save(root: Path, data: dict) -> None:
    root.mkdir(parents=True, exist_ok=True)
    p = gb_path(root)
    tmp = p.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, indent=2), encoding="utf-8")
    os.replace(tmp, p)


def cmd_init(a) -> int:
    root = Path(a.root)
    data = load(root)
    (root / "courses").mkdir(parents=True, exist_ok=True)
    save(root, data)
    print(f"gradebook ready: {gb_path(root)} ({len(data['events'])} events)")
    return 0


def cmd_record(a) -> int:
    root = Path(a.root)
    if a.event not in EVENTS:
        print(f"error: --event must be one of {', '.join(EVENTS)}")
        return 2
    data = load(root)
    course = packet(root, a.course)
    sha = None
    p = policy.DEFAULT
    if a.event not in ('placement', 'enrolled', 'baseline') or a.grade or a.self_grade or a.scores:
        p, sha = policy.signed(course)
        previous = data.setdefault('policies', {}).setdefault(a.course, {'sha256': sha, 'policy': p})
        if previous['sha256'] != sha:
            raise ValueError('policy already locked; use a new course ID for a revised packet')
    rubric_sha = None
    if a.event in ('attempt', 'eval', 'retention'):
        if not a.exam:
            raise ValueError('a signed assessment requires --exam')
        rubric_sha = policy.signed_rubric(course, a.exam)
    if a.scores is not None:
        if a.grade is not None or a.event not in GRADED_EVENTS:
            raise ValueError('use --scores instead of --grade on a graded event')
        a.scores = json.loads(a.scores)
        a.grade = policy.rollup(p, a.scores, a.must_pass)
    elif a.must_pass:
        raise ValueError('--must-pass requires --scores')
    if a.grade is not None and a.grade not in p['bands'] and a.grade != 'I':
        raise ValueError('grade is outside the approved scale')
    if a.self_grade is not None and a.self_grade not in p['bands']:
        raise ValueError('self-grade is outside the approved scale')
    if a.event == 'attempt':
        if not (a.exam and a.attempt and a.grade):
            raise ValueError('attempt requires --exam, --attempt and a grade or scores')
        prior = [e for e in data['events'] if e['course'] == a.course and e['student'] == a.student
                 and e.get('exam') == a.exam and e['event'] == 'attempt' and e.get('grade') != 'I']
        if a.attempt != str(len(prior) + 1) or len(prior) >= p['max_attempts']:
            raise ValueError('expected next available attempt within policy limit')
        if a.grade != 'I' and not policy.passing(p, a.grade) and not (a.failure_key or '').strip():
            raise ValueError('record a stable --failure-key criterion:reason on a failed attempt')
        if a.failure_key and (a.grade == 'I' or policy.passing(p, a.grade)):
            raise ValueError('failure key only applies to failed attempts')
        if any(sum(e.get('failure_key') == key for e in prior) >= p['repeat_limit']
               for key in {e.get('failure_key') for e in prior} - {None}):
            raise ValueError('repeated failure limit reached; escalate')
    if a.event == 'graduated' and (not a.skill or not policy.passing(p, a.grade)):
        raise ValueError('graduation requires a skill and a passing grade')

    ev = {
        "ts": now(),
        "student": a.student,
        "course": a.course,
        "event": a.event,
    }
    for k in ("exam", "attempt", "grade", "self_grade", "skill", "notes",
              "attribution", "evidence", "entrustment"):
        v = getattr(a, k, None)
        if v not in (None, ""):
            ev[k] = v
    if sha:
        ev['policy_sha256'] = sha
    if rubric_sha:
        ev['rubric_sha256'] = rubric_sha
    if a.scores:
        ev.update(scores=a.scores, must_pass=a.must_pass)
    if a.failure_key:
        ev['failure_key'] = a.failure_key
    if a.cost is not None:
        ev['cost_usd'] = a.cost
    if a.calibration is not None:
        ev['calibration_gap'] = a.calibration
    elif a.self_grade and a.grade in p['bands']:
        ev['calibration_gap'] = round(p['bands'][a.self_grade][0] - p['bands'][a.grade][0], 2)
    data["events"].append(ev)
    save(root, data)
    print(f"recorded: {a.student} / {a.course} / {a.event}" + (f" / {a.grade}" if a.grade else ""))
    return 0


def _by_student(data: dict) -> dict:
    out: dict[str, list] = {}
    for ev in data["events"]:
        out.setdefault(ev["student"], []).append(ev)
    return out


def cost_summary(events):
    estimates = [e['cost_usd'] for e in events if e.get('cost_usd') is not None]
    amount = f'${round(sum(estimates), 4)}' if estimates else 'unknown'
    return f'estimated cost: {amount} (recorded estimates only)'


def cmd_show(a) -> int:
    data = load(Path(a.root))
    groups = _by_student(data)
    targets = [a.student] if a.student else sorted(groups)
    if not targets:
        print("gradebook is empty")
        return 0
    for s in targets:
        evs = groups.get(s, [])
        print(f"\n=== {s} ({len(evs)} events) ===")
        for e in evs:
            bits = [e["ts"], e["event"]]
            for k in ("course", "exam", "attempt", "grade", "self_grade",
                      "calibration_gap", "entrustment", "skill", "attribution"):
                if e.get(k) not in (None, ""):
                    bits.append(f"{k}={e[k]}")
            line = "  " + "  ".join(str(b) for b in bits)
            if e.get("notes"):
                line += f"\n      {e['notes']}"
            print(line)
        print("  -- " + cost_summary(evs))
        for summary in summaries(data, evs):
            print('  -- ' + summary)
    return 0


def summaries(data, events):
    # Never combine scores (or calibration points) from different scales.
    groups = {}
    for e in events:
        if e['event'] in GRADED_EVENTS:
            groups.setdefault((e['course'], e.get('policy_sha256')), []).append(e)
    for (course, digest), rows in groups.items():
        p = data['policies'][course]['policy'] if digest else policy.DEFAULT
        points = [Fraction(str(p['bands'][e['grade']][0])) for e in rows if e.get('grade') in p['bands']]
        if points:
            mean = sum(points) / len(points)
            label = digest[:8] if digest else 'legacy'
            yield f'{course} [{label}] graded mean: {float(mean):.2f} ({policy.band(p, mean)})'
        gaps = [e['calibration_gap'] for e in rows if 'calibration_gap' in e and e.get('grade') in p['bands']]
        if gaps:
            yield f'{course} mean signed calibration gap: {sum(gaps)/len(gaps):.2f}'


def active_graduations(events):
    active = {}
    for event in events:
        skill = event.get("skill")
        if event["event"] == "graduated" and skill:
            active[skill] = event
        elif event["event"] == "withdrawn":
            active.pop(skill, None)
    return list(active.values())


def cmd_transcript(a) -> int:
    """What a student provably knows: graduated skills only."""
    data = load(Path(a.root))
    groups = _by_student(data)
    targets = [a.student] if a.student else sorted(groups)
    for s in targets:
        grads = [e for e in groups.get(s, []) if e["event"] == "graduated"]
        active_grads = active_graduations(groups.get(s, []))
        print(f"\n=== transcript: {s} ===")
        if not active_grads:
            print("  no graduated skills — nothing provably learned")
        for e in active_grads:
            print(f"  {e.get('skill')}  grade={e.get('grade', '?')}  (course={e.get('course')}, {e['ts'][:10]})"
                  + (f"  — {e['notes']}" if e.get("notes") else ""))
        open_courses = sorted({e.get("course") for e in groups.get(s, [])
                               if e["event"] in ("enrolled", "signoff")}
                              - {e.get("course") for e in grads}
                              - {e.get("course") for e in groups.get(s, []) if e["event"] in ("escalated", "withdrawn")})
        for c in open_courses:
            if c:
                print(f"  [in progress] {c}")
    return 0


def cmd_render(a) -> int:
    root = Path(a.root)
    data = load(root)
    groups = _by_student(data)
    lines = ["# Gradebook", "", f"_regenerated {now()} — do not hand-edit; see gradebook.json_", ""]
    if not groups:
        lines.append("No training recorded yet.")
    for s in sorted(groups):
        evs = groups[s]
        grads = active_graduations(evs)
        esc = [e for e in evs if e["event"] == "escalated"]
        ent_parts = [f"{e.get('skill', '?')}=L{e['entrustment']}" for e in grads if e.get("entrustment")]
        lines += [f"## {s}", "",
                  f"- graduated skills: {', '.join(e.get('skill', '?') for e in grads) or 'none'}",
                  *['- ' + summary for summary in summaries(data, evs)],
                  f"- entrustment: {', '.join(ent_parts) or 'n/a'}",
                  f"- escalations: {len(esc)}",
                  "- " + cost_summary(evs), "",
                  "| when | event | course | exam | attempt | grade | notes |",
                  "|---|---|---|---|---|---|---|"]
        for e in evs:
            lines.append("| {} | {} | {} | {} | {} | {} | {} |".format(
                e["ts"][:16], e["event"], e.get("course", ""), e.get("exam", ""),
                e.get("attempt", ""), e.get("grade", e.get("skill", "")),
                (e.get("notes", "") or "").replace("|", "/").replace("\n", " ")))
        lines.append("")
    out = root / "GRADEBOOK.md"
    root.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {out}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Training gradebook")
    ap.add_argument("--root", default=str(DEFAULT_ROOT))
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("init").set_defaults(fn=cmd_init)

    c = sub.add_parser('policy', help='create or validate course policy and print digest')
    c.add_argument('--course', required=True)
    c.set_defaults(fn=cmd_policy)

    r = sub.add_parser("record")
    r.add_argument("--student", required=True)
    r.add_argument("--course", required=True)
    r.add_argument("--event", required=True, choices=EVENTS)
    r.add_argument("--exam")
    r.add_argument("--attempt")
    r.add_argument('--grade', help='approved band, or I for a pre-work harness failure')
    r.add_argument('--scores', help='JSON object of criterion IDs to bands')
    r.add_argument('--must-pass', action='append', default=[], help='required criterion ID; repeatable')
    r.add_argument('--failure-key', help='stable criterion:reason for repeat detection')
    r.add_argument("--skill")
    r.add_argument("--self-grade", help="the student's own grade — feeds calibration gap")
    r.add_argument("--calibration", type=float,
                   help="override the computed gap (points, self minus actual)")
    r.add_argument("--entrustment", type=int, choices=(1, 2, 3, 4, 5),
                   help="supervision level at graduation (ten Cate)")
    r.add_argument("--attribution", choices=("student", "lesson", "rubric", "subject"),
                   help="for escalated/rubric-fault: whose fault, honestly")
    r.add_argument("--evidence", help="path to the course/attempt folder")
    r.add_argument("--notes")
    r.add_argument("--cost", type=float, help="reported USD estimate from the attempt's usage.json")
    r.set_defaults(fn=cmd_record)

    s = sub.add_parser("show")
    s.add_argument("--student")
    s.set_defaults(fn=cmd_show)

    t = sub.add_parser("transcript")
    t.add_argument("--student")
    t.set_defaults(fn=cmd_transcript)

    sub.add_parser("render").set_defaults(fn=cmd_render)

    a = ap.parse_args()
    try:
        return a.fn(a)
    except (ValueError, TypeError, OSError, OverflowError) as exc:
        ap.error(str(exc))


if __name__ == "__main__":
    sys.exit(main())

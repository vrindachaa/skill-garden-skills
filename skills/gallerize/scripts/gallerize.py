#!/usr/bin/env python3
"""Validated, explicit renderer registry for Gallerize collections."""
import argparse
import json
from pathlib import Path


def validate(manifest):
    if not isinstance(manifest, dict):
        raise ValueError("expected a manifest object")
    representation = manifest.get("representation")
    if not isinstance(representation, dict) or not isinstance(representation.get("type"), str):
        raise ValueError("manifest needs an explicit representation.type")
    if representation.get('approved') is not True:
        raise ValueError('representation.approved must be true')
    if not isinstance(manifest.get("items"), list) or not manifest["items"]:
        raise ValueError("manifest needs a non-empty items list")
    ids = [item.get("id") for item in manifest["items"] if isinstance(item, dict)]
    if len(ids) != len(manifest["items"]) or any(not isinstance(v, str) or not v.strip() for v in ids) or len(set(ids)) != len(ids):
        raise ValueError("each item needs a unique non-empty id")
    edges = manifest.get('relationships', [])
    known = set(ids)
    if not isinstance(edges, list) or any(not isinstance(e, dict) or any(
            not isinstance(e.get(k), str) or e[k] not in known for k in ('from', 'to')) for e in edges):
        raise ValueError('relationships must reference existing item IDs')
    return representation["type"]


def render_garden(manifest):
    from gallerize_beds import build
    return build(manifest)


def render_orbit_map(manifest):
    """Plot indexed bodies; only documented edges become routes."""
    from math import cos, sin, tau
    items = manifest["items"]
    names = {item["id"]: str(item.get("title", item["id"])) for item in items}
    edges = manifest.get("relationships", [])
    index = {key: i for i, key in enumerate(names)}
    radius = max(105, 48 * len(items) / tau)
    size = round(2 * radius + 80)
    coords = [(size / 2 + radius * sin(tau*i/len(items)),
               size / 2 - radius * cos(tau*i/len(items))) for i in range(len(items))]
    routes, bodies, details = [], [], []
    outgoing = [[] for _ in items]
    for edge in edges:
        source, target = edge.get("from"), edge.get("to")
        i, j = index[source], index[target]
        x,y = coords[i]; u,v = coords[j]
        routes.append(f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" stroke="#73b4af"/>')
        outgoing[i].append(f'<a href="#node-{j}">→ {_escape(names[target])}</a>')
    for i, (x,y) in enumerate(coords):
        item = items[i]
        name = _escape(names[item['id']])
        bodies.append(f'<a href="#node-{i}" aria-label="{name}"><title>{name}</title><circle cx="{x}" cy="{y}" r="20"/><text x="{x}" y="{y+5}" text-anchor="middle">{i+1}</text></a>')
        summary = _escape(item.get('summary', ''))
        links = ' · '.join(outgoing[i]) or 'No outgoing links'
        details.append(f'<section id="node-{i}" tabindex="-1"><h2>{i+1} · {name}</h2><p>{summary}</p>{links} · <a href="#map">Return to orbit</a></section>')
    title = _escape(manifest.get('title', 'Collection'))
    return f'''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><style>body{{background:#091521;color:#e1eee9;font:16px system-ui;max-width:68rem;margin:auto;padding:1rem;overflow-wrap:anywhere}}a{{color:#86e3cd}}svg{{display:block;margin:auto}}div{{overflow:auto}}circle{{fill:#99dbc8}}a:is(:hover,:focus) circle{{fill:#ffd38d}}section{{display:none}}section:target{{display:block;border-left:3px solid #ffd38d;padding:1rem}}</style>
<main id="map" tabindex="-1"><h1>{title}</h1><p>orbit-map · Select a number to explore its outgoing connections.</p>
<div><svg width="{size}" height="{size}" viewBox="0 0 {size} {size}"><circle style="fill:none" stroke="#475567" cx="{size/2}" cy="{size/2}" r="{radius}"/>{''.join(routes)}{''.join(bodies)}</svg></div>{''.join(details)}</main>'''


def _escape(value):
    import html
    return html.escape(str(value), quote=True)


RENDERERS = {"bed-garden": render_garden, "orbit-map": render_orbit_map}


def render(manifest):
    renderer_type = validate(manifest)
    try:
        renderer = RENDERERS[renderer_type]
    except KeyError as exc:
        raise ValueError(f"unsupported representation type: {renderer_type}") from exc
    return renderer(manifest)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest")
    parser.add_argument("-o", "--out", required=True)
    args = parser.parse_args()
    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    output = render(manifest)
    Path(args.out).write_text(output, encoding="utf-8")
    print(f"wrote {args.out} ({len(manifest['items'])} items)")


if __name__ == "__main__":
    main()

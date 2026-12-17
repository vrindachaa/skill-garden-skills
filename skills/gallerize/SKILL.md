---
name: gallerize
description: Design a browsable visual world for a real collection.
author: V (vrindachaa), Hermes Agent
license: MIT
metadata:
  published: true
tags: [skill-library, course-design]
---

# Gallerize

Use when a list of real objects should become a place to explore. A coat of paint on a card grid is not a representation.

1. Inspect the named material. Record item IDs, grouping, provenance, measured quantities, and sourced relationships. Keep uncertainty; don't invent connections for a prettier picture.
2. Propose distinct representation contracts when direction is unresolved; each should change entity, spatial logic, interaction and narrative, not merely palette. If a direction is already approved and implementation requested, proceed without another approval gate.
3. Record the approved contract in the project manifest following `references/representation-contract.md`. `scripts/gallerize.py` dispatches only registered `representation.type` values after checking approval, IDs and edges. It supports `bed-garden` and `orbit-map`; the legacy `scripts/gallerize_beds.py` accepts only approved `bed-garden` manifests. To extend, add a renderer function in `gallerize.py`, register its exact type in `RENDERERS`, document its contract, and test valid dispatch plus rejection before dispatch. Never load code from a manifest path.
4. The garden implementation is conditional on the approved representation mapping items to plants. Consult `references/botanical-scene.md` and `references/flower-morphology.md` only then. Use trusted manifests; review embedded full text before distributing HTML.
5. Let the visitor inspect one object and travel along a real edge. Show units for quantitative encodings. Keep keyboard selection independent of animation, make the dossier dismissible, and offer a static alternative to motion.
6. Exercise all items on desktop and a narrow viewport; inspect screenshots at rest and on selection. Check totals and edges against the manifest, check focus and overflow, then deliver the artifact with its regeneration command and limitations.
7. Rebuild to a fresh output from the saved manifest and generator. Give the working directory and exact command you ran, including input and output paths. Reopening or hand-editing HTML is not regeneration. If the approved type is unregistered, ship and test its project-local registry extension with the manifest; never substitute a built-in type or claim the stock command supports it.

---
tags: [skill-library, course-design]
---

# Skill Garden

Individual, installable agent skills by V. Each directory in `skills/` is a reviewed release edition with its own instructions and supporting files. The private garden, development skills, training records and agent profiles are not distributed here.

## Take a cutting

For example, install just **brainstorm**:

| Agent | Run in your terminal |
| --- | --- |
| Hermes | `hermes skills install vrindachaa/skill-garden-skills/skills/brainstorm` |
| Claude Code | `npx skills add vrindachaa/skill-garden-skills --skill brainstorm -a claude-code` |
| Codex | `npx skills add vrindachaa/skill-garden-skills --skill brainstorm -a codex` |

For another skill, replace `brainstorm` with its directory name. Run the `npx` commands from the project you want to use the skill in. Read each skill's requirements first: installing a skill does not install external tools, configure Hermes profiles, or grant access to an API.

## Terminal field guide

Run `sk-garden` in a terminal (or `sk-garden browse`) to pick a skill, see its description, choose an agent and confirm the destination. Type `/word` to filter, `/` to reset, or `q` to leave without installing. `list` and `add` remain available for scripts.

Opening the interactive field guide opens the rose, peony, cosmos and iris together, in the menu itself. Direct installs, plain `npm install`, pipes and CI stay quiet. Set `SK_GARDEN_MOTION=off` to skip the animation.

## Search this project

Run `sk-garden search design` or type `/design` in the garden. Search matches names and descriptions across the packaged garden and installed skills under `.claude/skills`, `.agents/skills` and `.hermes/skills` in the directory where you launched it. A dot beside a skill marks a local copy. Local-only skills are inspectable, not installable from the package. `list` still lists only the published editions.

To change project, type `:cd` at the garden prompt, or launch `sk-garden browse --pick-dir`. Type a relative or absolute path (or `~/`); matching folders appear as you type. Use ↑/↓ to highlight, Tab to descend, Enter to use the folder, or Esc to cancel. Search and any confirmed installs use the selected folder for this session only. For scripts use `sk-garden search design --project "path/to/project"`. The picker reads directories on demand, not a whole-drive index. No session transcripts, global profiles, or online search service are involved.

## npm package

Requires Node.js 18+ and npm. From a checkout, run `npm pack`, then install the resulting `.tgz` in a separate project with `npm install --save-dev /path/to/package.tgz`. Nothing is installed into an agent automatically.

```sh
npx sk-garden list
npx sk-garden add brainstorm --agent claude-code
```

Choose `claude-code`, `codex`, or `hermes`. This copies only the selected skill's reviewed files into this project's `.claude/skills`, `.agents/skills`, or `.hermes/skills` respectively. It refuses to overwrite an existing skill. For Hermes, use a Git checkout and review the skill before trusting the project. For a profile-wide Hermes installation with the Hub scanner, use the native Hermes command above instead.

The npm package has no runtime dependencies or installation hooks. Its `files` allowlist enumerates individual release files. Update it only after verifying a new release set against the canonical opt-ins; never package a live profile directory.

## Release policy

A canonical skill must explicitly opt in with the YAML boolean `metadata.published: true`. Missing, false or string values do not qualify. A public edition is reviewed separately; opting in does not automatically upload local files. Public Git history remains public even if a later release removes a skill.

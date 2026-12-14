---
name: which-skill
description: Help the user pick the right skill when they do not know which one to use, or want to know what skills exist. Use when the user asks "which skill", "what skills do I have", "有没有 skill 能…", "不知道用哪个", "该用什么 skill", or describes a goal and seems unaware a skill fits it. Searches the local skill catalog first, then asks at most 2-3 clarifying questions and recommends a skill with an exact phrase to say.
---

# Which skill

Most skills on this machine are hidden from you: 86 of the 95 carry `disable-model-invocation: true`, so you cannot see their descriptions and will not think of them on your own. **Never recommend a skill from memory.** Always look it up in the catalog, then confirm by reading the skill itself.

## 1. Search the catalog

Read `skill_catalog.json` in this skill's own folder (one row per skill: `n` name, `o` origin `pstack`|`matt`, `v` `auto`|`manual`, `d` description). It is generated from the installed skills by the skills-kit's `tools/build_catalog.py` and bundled here on install.

Pick candidates by matching the user's goal against the descriptions. For vague phrasing, also check the scenario table at the top of `SKILLS-CN.md` in this folder (the full handbook).

## 2. Narrow with at most three questions

Ask only what changes the recommendation. Number the questions and give your recommended answer for each, so "yes" is enough to proceed. Skip questions whose answer you can infer. If the first candidate is clearly right, skip this step and recommend directly.

Things that usually matter:

- **Stage** — still shaping the idea, planning, writing code, verifying, cleaning up, or writing docs for agents.
- **Clarity** — can the user state the requirement, or only the goal?
- **Scope** — one file, one feature, the whole project.
- **Whether the project builds and runs locally** — several verification skills need that.

## 3. Recommend

Give, in this order:

1. **The skill to use**, and one sentence on why it fits.
2. **The exact phrase to say**, in a quote block, naming the skill. The user must name it; you cannot invoke a manual-only skill yourself.
3. **What will happen next**, so the user knows what to expect.
4. **At most two alternatives**, each with the situation where it is the better choice.
5. **A warning** if the skill is limited in DSH (see the compatibility section of `SKILLS-CN.md` in this folder) or needs extra software.

When the user asks "what do I have", answer from the catalog grouped by purpose, not as an alphabetical dump. Mention that everything except nine skills must be named by the user.

## 4. Keep the answer short

The user is stuck and wants a next step. A recommendation with one phrase to copy is the whole deliverable. Do not explain the skill system unless asked.

## Catalog maintenance

If `skill_catalog.json` is missing, tell the user to run `python tools/build_catalog.py` and then `python tools/install_kit_skills.py` in the skills-kit folder (the update job does both automatically). As a fallback, read the frontmatter of `~/.agents/skills/*/SKILL.md` directly.

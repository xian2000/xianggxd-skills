---
name: which-skill
description: Help the user pick the right skill when they do not know which one to use, or want to know what skills exist. Use when the user asks "which skill", "what skills do I have", "有没有 skill 能…", "不知道用哪个", "该用什么 skill", or describes a goal and seems unaware a skill fits it. Also when the user says "沉淀", "写个 skill", "记下来", or "save this as a skill" about work just finished — capture it as a new skill (section 5). Searches the local skill catalog first, then asks at most 2-3 clarifying questions and recommends a skill with an exact phrase to say.
---

# Which skill

Most skills on this machine are hidden from you: every row with `v: "manual"` in the catalog (the large majority) carries `disable-model-invocation: true`, so you cannot see their descriptions and will not think of them on your own. **Never recommend a skill from memory.** Always look it up in the catalog, then confirm by reading the skill itself.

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

When the user asks "what do I have", answer from the catalog grouped by purpose, not as an alphabetical dump. Mention that every skill marked `manual` in the catalog must be named by the user.

## 4. When nothing fits

If no catalog entry covers the goal, say so plainly and give the best next step you can (do it without a skill, or the closest skill with its gap stated). Then add exactly one sentence, and only in this case: 这类事如果常做，可以沉淀成 skill——说「把刚才的做法沉淀成 skill」即可。Do not repeat the hint on later turns.

## 5. Capture a skill

Triggered by "沉淀", "写个 skill", "记下来", "save this as a skill" about work the user just did with you.

1. If it is not obvious which approach to capture, ask one question: 刚才哪一步值得写成 skill？
2. Load `writing-for-agents` with the `skill` tool and draft the skill from the user's description of what worked. Keep only text that changes a decision; drop the rest.
3. Save as `skills\<name>\SKILL.md` in the skills-kit repo: use the current working directory if it contains `tools\install_kit_skills.py`; otherwise ask the user for the repo path once. Add `disable-model-invocation: true` only when the user should always be the one to decide when it runs.
4. Run `python tools\install_kit_skills.py`, then `python tools\verify_kit.py` and confirm it prints `RESULT: ALL PASS`.
5. Tell the user: the new skill is visible only in a new session (or after a DSH restart), and `python tools\sync_repo.py` shares it to other machines.

Signals that something is worth capturing, if the user asks: the same instruction given twice; work that outlives the session; the same AI mistake corrected again; a long hunt for the right skill; an approach the user wants to keep.

## 6. Keep the answer short

The user is stuck and wants a next step. A recommendation with one phrase to copy is the whole deliverable. Do not explain the skill system unless asked.

## Catalog maintenance

If `skill_catalog.json` is missing, tell the user to run `python tools/build_catalog.py` and then `python tools/install_kit_skills.py` in the skills-kit folder (the update job does both automatically). As a fallback, read the frontmatter of `~/.agents/skills/*/SKILL.md` directly.

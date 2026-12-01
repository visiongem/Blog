---
name: brand-voice
description: Extract or update the author's writing voice from representative Chinese articles, or match an explicitly supplied sample. Use when voice analysis is requested; do not rerun it for every article.
---

# Brand Voice

Read AGENTS.md for project scope. The adjacent `../stop-slop/SKILL.md` governs prose style whenever another voice recommendation conflicts with it.

## Source selection

Use samples supplied or endorsed by the user first, followed by relevant recent articles in this repository. Identify the actual audience and genre: technical explanation, learning notes, opinion, or personal narrative. Preserve differences between genres rather than imposing one article's format on all writing.

A single example supports a tentative profile, not universal claims about the author. Distinguish explicit preferences from inferred tendencies. Do not infer that every article needs a fixed opening, metaphor, section count, diary ending, or reader pronoun ban.

## Analysis and reuse

Extract useful patterns in sentence rhythm, level of explanation, use of examples, claims, transitions, and reader address. Read [references/voice-profile-schema.md](references/voice-profile-schema.md) when producing a reusable profile. Name the samples and uncertainty behind the profile.

Reuse the latest confirmed profile for related work. Save a durable profile only when requested; otherwise return it in the conversation. A profile neither overrides stop-slop nor permits invented experiences, identities, results, or source material.

# Writing Skill Routing

## Source and precedence

Project skills live in `.agents/skills/`. Keep one canonical copy of each skill and reference supporting files relative to its folder. The retired blog-voice skill no longer applies.

Follow explicit user instructions and project rules. For prose-style disagreements among skills or inferred voice profiles, the project's `.agents/skills/stop-slop/SKILL.md` takes precedence. Preserve technical correctness, necessary factual qualifications, code, URLs, quotes, and frontmatter during style edits. Use the project file by path when a user-installed skill has the same name; do not combine competing versions.

## Task routing

| Task | Read before doing the work |
| --- | --- |
| Draft or substantively rewrite an article | [article-writing](../.agents/skills/article-writing/SKILL.md), then [stop-slop](../.agents/skills/stop-slop/SKILL.md) for prose review |
| Check article accuracy and beginner readability | [article-writing](../.agents/skills/article-writing/SKILL.md) for evidence checks and [stop-slop](../.agents/skills/stop-slop/SKILL.md) for language |
| Polish wording or titles only | [stop-slop](../.agents/skills/stop-slop/SKILL.md); preserve the title's factual promise |
| Extract or update a writing voice | [brand-voice](../.agents/skills/brand-voice/SKILL.md); use real samples and retain genre differences |
| Adapt an article for another platform | [content-engine](../.agents/skills/content-engine/SKILL.md), plus [stop-slop](../.agents/skills/stop-slop/SKILL.md) when rewriting prose |
| Research a market or compare competitors | [market-research](../.agents/skills/market-research/SKILL.md) |
| Generate, upload, or insert images | [IMAGE_PUBLISHING.md](IMAGE_PUBLISHING.md); load writing skills only if prose is also being changed |
| Maintain project configuration or docs | [PROJECT_GUIDELINES.md](PROJECT_GUIDELINES.md); article-writing is not required |

Read the selected SKILL.md and only its relevant references. Do not load every skill for every task. State which skill is being applied when first using it in a conversation; never claim invocation merely because its folder exists.

## Discovery and tool entry points

Codex and Gemini CLI document `.agents/skills/` as a project skill discovery location. Discovery is separate from invocation: descriptions help selection; the routing table makes the intended workflow explicit. This does not guarantee support in every AI client or version.

- Codex: AGENTS.md points here. Check the available skill list after migration; restart if discovery has not refreshed.
- Gemini CLI: GEMINI.md imports AGENTS.md. Start in the repository root, then use `/skills list` and `/skills reload` to inspect or refresh discovery.
- Claude: CLAUDE.md points to AGENTS.md; read relevant skill files by their routed paths. This entry does not assert native skill discovery from `.agents/skills/` in every Claude version.
- Cursor: `.cursor/rules/skills.mdc` points to AGENTS.md and this table. It contains no separate skill implementation.

Existing uncommitted skills under `wechat/skills/` are not part of this migration or the shared default workflow. Preserve them until the owner separately requests their integration.

## Verification

After changing routing, check that paths and references resolve, skill frontmatter is valid, obsolete tool paths are absent from active rules, and stop-slop remains the style authority. Inspect each client's actual skill list before claiming automatic discovery was verified.

Official references checked on 2026-12-01:

- [Codex skills](https://learn.chatgpt.com/docs/build-skills)
- [Gemini CLI skills](https://geminicli.com/docs/cli/using-agent-skills/)
- [Gemini project context and imports](https://geminicli.com/docs/cli/gemini-md/)

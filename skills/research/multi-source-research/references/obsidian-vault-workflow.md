# Obsidian Vault Research Workflow

**Pattern established:** Multi-source research → structured markdown → organized Obsidian vault

## When to Use
- After completing multi-source research sweep
- Deliverable is a knowledge base for future reference
- User wants organized, queryable research in Obsidian

## Output Structure

```
Hermes/Research/<Topic>/
├── <Topic>-Explainer-Video-Generation.md      # Main knowledge base (all tiers)
├── Free-Code-Only-<Topic>-Research.md         # Focused report (free/code-only only)
├── Multi-Platform-<Topic>-Research.md         # Full sweep (all tiers + platforms)
└── (optional) Independent analysis notes
```

## Three-Document Pattern

| Document | Purpose | Audience |
|----------|---------|----------|
| **Main KB** | Comprehensive: all tiers, decision matrix, workflows, verified claims, gaps | Primary reference |
| **Free/Code-Only** | Tier 1 only: zero cost, local render, local TTS/ASR | Budget-constrained creators |
| **Multi-Platform** | Full sweep: GitHub, YouTube, X.com, Instagram, all tiers | Platform-specific insights |

## Required Sections (All Documents)

1. **Executive Summary** with tier/decision matrix
2. **Detailed tool/skill breakdown** (stars, stack, workflow, performance)
3. **Comparative Decision Matrix** (your need → best tool)
4. **Quick-Start Commands** (copy-paste ready)
5. **Common Stack & Requirements**
6. **Real Workflows Used by Creators** (numbered steps, results)
7. **Verified Claims & Sources** table
8. **Gaps & Caveats** table
9. **Related Files** index

## Formatting Standards

- **LaTeX delimiters** for math: `$...$` inline, `$$...$$` display (never backticks)
- **Tables** for comparisons (GitHub-flavored markdown)
- **Verified claims table** with columns: Claim | Source | Verification
- **Gaps table** with columns: Gap | Status | Needed
- **Code blocks** with language tags and comments
- **TOC** at top for documents >5 sections

## Obsidian Vault Path

```
~/Documents/Obsidian Vault/Hermes/Research/<Topic>/
```

## File Naming Convention

```
<Topic>-Explainer-Video-Generation.md          # Main KB
Free-Code-Only-<Topic>-Research.md              # Focused
Multi-Platform-<Topic>-Research.md              # Full sweep
```

## Quick-Start Template (Append to each doc)

```bash
# 1. anything2explainer (full pipeline)
"$PWD/anything2explainer" " $PWD " ~

# 2. video-talkcraft (voiceover-driven)
npx skills add Vincentwei1021/video-talkcraft

# 3. claude-remotion-skill (motion craft rules)
git clone https://github.com/haidrrrry/claude-remotion-skill.git
mkdir -p ~/.claude/skills
cp -r claude-remotion-skill/remotion-motion-graphics ~/.claude/skills/

# 4. remotion-motion-graphics-skill (production suite)
npx skills add liamrjohnston/remotion-motion-graphics-skill

# 5. YouTube-AI-Motion-Graphics (design system boards)
git clone https://github.com/sirioberati/YouTube-AI-Motion-Graphics
cd YouTube-AI-Motion-Graphics
bash tools/setup-check.sh
```

## Verified Claims Table Format

| Claim | Source | Verification |
|-------|--------|--------------|
| anything2explainer: 9-stage pipeline, 4 checkpoints | GitHub repo, SKILL.md | ✅ Direct from repo |
| video-talkcraft: 108 motion cards, 9 min render | GitHub README | ✅ Repo |

## Gaps & Caveats Table Format

| Gap | Status |
|-----|--------|
| anything2explainer: Windows full render not verified | ⚠️ Git Bash + Python + Node + FFmpeg required |

---

*This reference added from motion graphics research conversation (Dec 2026)*
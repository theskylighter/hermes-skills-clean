#!/usr/bin/env bash
# vox-reel-maker Quick Start Script
# Run this in your project directory to set up the Vox Reel Maker workflow

set -e

echo "🎬 Vox Reel Maker — Quick Setup"
echo "================================"
echo ""

# Check prerequisites
echo "📋 Checking prerequisites..."

check_cmd() {
    if command -v "$1" &> /dev/null; then
        echo "  ✅ $1: $(command -v $1)"
    else
        echo "  ❌ $1: NOT FOUND — please install"
        MISSING=1
    fi
}

check_cmd claude
check_cmd ffmpeg
check_cmd node
check_cmd npm

if [ -n "$MISSING" ]; then
    echo ""
    echo "Please install missing tools first."
    exit 1
fi

# Check for API keys
echo ""
echo "🔑 Checking API configuration..."

if [ -z "$NANO_BANANA_API_KEY" ]; then
    echo "  ⚠️  NANO_BANANA_API_KEY not set"
    echo "     Export it: export NANO_BANANA_API_KEY='your-key'"
    echo "     Get one at: https://nano-banana.ai"
else
    echo "  ✅ NANO_BANANA_API_KEY configured"
fi

# Create project structure
echo ""
echo "📁 Creating project structure..."

mkdir -p assets/images assets/audio assets/references output/renders output/storyboard

# Copy reference files
SKILL_DIR="$HOME/.hermes/skills/vox-reel-maker"
if [ -d "$SKILL_DIR" ]; then
    echo "  📋 Copying reference templates..."
    cp -r "$SKILL_DIR/references"/* assets/references/ 2>/dev/null || true
    echo "  ✅ References copied to assets/references/"
else
    echo "  ⚠️  Skill not found at $SKILL_DIR"
    echo "     Install with: npx skills add <this-skill-repo>"
fi

# Create starter files
echo ""
echo "📝 Creating starter templates..."

cat > assets/references/MY_STORY.md << 'EOF'
# My Vox Reel Story

## Topic
[Your topic here — e.g., "How Beethoven composed while deaf"]

## Angle
[Your unique angle — NOT generic. What's the hook?]

## Script (with timestamps)
[Paste your narration script here. Mark paragraph breaks with blank lines.]

## Primary Sources
- [BBC article / FBI doc / podcast / paper with URL]
- [Source 2]
- [Source 3]

## Reference Reels (3-5)
1. [URL] — [what you like about it]
2. [URL] — [what you like about it]
3. [URL] — [what you like about it]

## Audio
- [ ] Narration recorded/generated
- [ ] Word-level timestamps extracted (WhisperX/FireRed ASR)
- [ ] Music selected (if any)

## Visual DNA Target
- Font: [exact font from references]
- Palette: [5-6 colors from references]
- Style: [B&W / Color / Specific reference]
EOF

cat > assets/references/STORYBOARD.md << 'EOF'
# Storyboard — [Reel Title]

## Scene List
| Scene | Duration | Concept | Reference |
|-------|----------|---------|-----------|
| 1 | 3.0s | | |
| 2 | 4.5s | | |
| 3 | 3.5s | | |
| 4 | 4.0s | | |
| 5 | 3.0s | | |

## Scene Details
(Use template from references/storyboard-template.md)

### Scene 1: [Name]
- Duration: _____s
- Audio: _____–_____s
- Visual Concept: _____
- Layers: BG / Subject / FG / Text / Texture / Grain
- Animation: Entrance / Parallax / Text / Exit
- Audio Sync: Cut at _____ on _____

### Scene 2: [Name]
- Duration: _____s
- ...

### Scene 3: [Name]
- ...

## Image Generation List
- [ ] Scene 1: [subject] — green screen
- [ ] Scene 1: [prop] — green screen
- [ ] Scene 2: [subject] — green screen
- ...
EOF

echo "  ✅ Starter templates created in assets/references/"

# Summary
echo ""
echo "✅ Setup complete!"
echo ""
echo "📋 NEXT STEPS:"
echo "  1. Fill in assets/references/MY_STORY.md"
echo "  2. Analyze references using assets/references/reference-analysis-template.md"
echo "  3. Extract Vox Visual DNA → assets/references/vox-visual-dna.md"
echo "  4. Record narration → extract timestamps (WhisperX/FireRed ASR)"
echo "  5. Complete storyboard in assets/references/STORYBOARD.md"
echo "  6. Generate green-screen images (nano banana API)"
echo "  7. Set up PM + Builder chats (see references/pm-builder-prompts.md)"
echo "  8. Low-quality render v1 → iterate → final render"
echo ""
echo "📚 Full workflow: cat $SKILL_DIR/SKILL.md"
echo "💰 Cost estimate: ~$3-7 images + Claude Code usage"
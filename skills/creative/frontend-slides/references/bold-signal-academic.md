# Bold Signal Preset - Academic Project Usage

## Overview
Bold Signal preset used for OOAD Campus Placement System presentation - academic context, viva preparation.

## Preset Characteristics
- **Vibe**: Confident, bold, modern, high-impact
- **Layout**: Colored card on dark gradient, number top-left, navigation top-right, title bottom-left
- **Typography**:
  - Display: `Archivo Black` (900)
  - Body: `Space Grotesk` (400/500)
- **Colors**:
  ```css
  --bg-primary: #1a1a1a;
  --bg-gradient: linear-gradient(135deg, #1a1a1a 0%, #2d2d2d 50%, #1a1a1a 100%);
  --card-bg: #FF5722;
  --text-primary: #ffffff;
  --text-on-card: #1a1a1a;
  ```
- **Signature Elements**: Bold colored card as focal point, large section numbers (01, 02), navigation breadcrumbs, grid-based layout

## Academic Adaptations
- **Content Density**: High density / reading-first (viva preparation)
- **Slides**: 21 slides covering theory, patterns, UML, code, viva prep
- **Mermaid Diagrams**: Embedded for patterns, UML, class relationships
- **Code Snippets**: Monospace font, syntax highlighting
- **Viva Prep Slides**: One-page cheat sheet, topic frequency table

## Navigation & Interactions
- Keyboard: Arrow keys, Space, Page Up/Down, Home, End
- Touch/swipe support for mobile
- Progress bar at bottom
- Edit mode: Press 'E' key or hover top-left corner
- Auto-save to localStorage
- Export/print support

## Academic Context Notes
- **Bold Signal** chosen for: Confident, high-impact academic presentation
- **Dark theme** suitable for projector/screen presentation
- **Large section numbers** (01, 02) help examiner track structure
- **Navigation breadcrumbs** show current section
- **Grid-based layout** ensures alignment and readability

## Generation Notes
- Used `creative/frontend-slides` skill Phase 2 style discovery
- Bold Signal selected as "safe preset" for academic context
- 21 slides generated with high-density content
- Mermaid diagrams rendered for: Strategy, Observer, Factory, Adapter, Decorator, Proxy, Class relationships, Activity, Sequence, State diagrams
- Code snippets with syntax highlighting using monospace font

## Pitfalls Avoided
- **No generic AI slop** - Distinctive orange accent, dark gradient, grid layout
- **No purple gradients** - Bold Signal uses orange/red accent on dark
- **No Inter/Roboto** - Archivo Black + Space Grotesk for distinctive typography
- **Fixed 16:9 stage** maintained throughout
- **No responsive reflow** - Slides scale uniformly

## Verification Checklist
- [ ] 1920x1080 stage maintained
- [ ] Mermaid diagrams render correctly
- [ ] Keyboard navigation works
- [ ] Edit mode (E key) functional
- [ ] Progress bar updates correctly
- [ ] Print/PDF export works
- [ ] All 21 slides render without overflow
- [ ] Code snippets readable
- [ ] Mermaid diagrams readable at presentation scale

## Reference Links
- Frontend Slides Skill: `~/.hermes/skills/creative/frontend-slides/SKILL.md`
- STYLE_PRESETS.md: Bold Signal definition
- viewport-base.css: Fixed stage CSS
- animation-patterns.md: Reveal animations
- html-template.md: HTML structure
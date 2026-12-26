# Instagram Safe Zones — Reels/Shorts/TikTok Caption Placement

## The Rule (from @naometzger)
> "If you're posting to Instagram ask it to make the captions and text in Instagram's safe zone."

---

## Platform Specs (2026)

### Instagram Reels (9:16 = 1080×1920)
| Zone | Dimensions | Purpose |
|------|------------|---------|
| **Full frame** | 1080 × 1920 | Video content |
| **Safe zone (90%)** | 972 × 1728 | All critical text/UI |
| **Top margin** | 96px | Status bar, notch |
| **Bottom margin** | 96px | Caption, handle, engagement bar |
| **Left/Right margin** | 54px each | Side UI, gestures |

### Instagram Feed (4:5 = 1080×1350)
| Zone | Dimensions | Purpose |
|------|------------|---------|
| **Full frame** | 1080 × 1350 | Video content |
| **Safe zone (90%)** | 972 × 1215 | All critical text/UI |
| **Top margin** | 67px | Header |
| **Bottom margin** | 67px | Caption area |
| **Left/Right margin** | 54px each | Side UI |

### YouTube Shorts (9:16 = 1080×1920)
| Zone | Dimensions | Purpose |
|------|------------|---------|
| **Full frame** | 1080 × 1920 | Video content |
| **Safe zone (85%)** | 918 × 1632 | All critical text/UI |
| **Bottom margin** | 180px | Channel name, subscribe, description |
| **Right margin** | 120px | Like/comment/share icons |

### TikTok (9:16 = 1080×1920)
| Zone | Dimensions | Purpose |
|------|------------|---------|
| **Full frame** | 1080 × 1920 | Video content |
| **Safe zone (80%)** | 864 × 1536 | All critical text/UI |
| **Bottom margin** | 250px | Caption, hashtags, sound, profile |
| **Right margin** | 150px | Like/comment/share/profile icons |
| **Left margin** | 80px | Profile pic (if duet/stitch) |

---

## Safe Zone Coordinates (1080×1920)

```
┌─────────────────────────────────────────────────────────────┐
│ 1080px                                                      │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ 54px ← MARGIN → 972px SAFE ZONE → 54px MARGIN →      │   │
│  │                                                      │ 96px TOP
│  │                                                      │   │
│  │           SAFE ZONE: 972 × 1728                      │   │
│  │                                                      │   │
│  │                                                      │   │
│  │                                                      │   │
│  │                                                      │   │
│  │                                                      │   │
│  │                                                      │   │
│  │                                                      │ 96px BOTTOM
│  └─────────────────────────────────────────────────────┘   │
│ 1920px                                                      │
└─────────────────────────────────────────────────────────────┘
```

**Safe Zone Rect:** `x=54, y=96, width=972, height=1728`

---

## Code Implementation

### Remotion: Safe Zone Helper
```typescript
// utils/safeZone.ts
export const SAFE_ZONES = {
  instagramReels: {
    frame: { width: 1080, height: 1920 },
    safe: { x: 54, y: 96, width: 972, height: 1728 },
    captionArea: { y: 1344, height: 384 }, // bottom 20%
  },
  instagramFeed: {
    frame: { width: 1080, height: 1350 },
    safe: { x: 54, y: 67, width: 972, height: 1215 },
  },
  youtubeShorts: {
    frame: { width: 1080, height: 1920 },
    safe: { x: 81, y: 81, width: 918, height: 1632 },
  },
  tiktok: {
    frame: { width: 1080, height: 1920 },
    safe: { x: 108, y: 192, width: 864, height: 1536 },
  },
} as const;

export function clampToSafeZone(
  x: number, 
  y: number, 
  width: number, 
  height: number, 
  platform: keyof typeof SAFE_ZONES = 'instagramReels'
): { x: number; y: number } {
  const zone = SAFE_ZONES[platform].safe;
  return {
    x: Math.max(zone.x, Math.min(x, zone.x + zone.width - width)),
    y: Math.max(zone.y, Math.min(y, zone.y + zone.height - height)),
  };
}

export function getCaptionSafeY(platform: keyof typeof SAFE_ZONES = 'instagramReels'): number {
  // Returns max Y for caption baseline (above bottom UI)
  const zones = {
    instagramReels: 1344,  // 1920 - 96 - 384 - 96 (caption area starts)
    instagramFeed: 1080,   // 1350 - 67 - 203 (approx)
    youtubeShorts: 1440,   // 1920 - 180 - 300
    tiktok: 1200,          // 1920 - 250 - 470
  };
  return zones[platform];
}
```

### CSS/HTML Overlay (for preview)
```html
<!-- Safe zone visualizer overlay -->
<div class="safe-zone-overlay" style="
  position: absolute;
  inset: 0;
  pointer-events: none;
  border: 2px dashed #00FF00;
  margin: 96px 54px; /* Instagram Reels */
  opacity: 0.5;
">
  <div style="
    position: absolute;
    bottom: 96px;
    left: 54px;
    right: 54px;
    height: 2px;
    background: #FF0000;
    opacity: 0.7;
  ">CAPTION LINE (y=1344)</div>
</div>
```

---

## Text Placement Rules

### Headlines
- **Position:** Top 1/3 of safe zone
- **Max width:** 90% of safe zone width (874px)
- **Font size:** 60–80px (Bold)
- **Line height:** 1.1

### Body Captions
- **Position:** Bottom 20% of safe zone (above y=1344 for Reels)
- **Max width:** 85% of safe zone width (826px)
- **Font size:** 28–36px (Regular)
- **Line height:** 1.4
- **Max lines:** 3 (then truncate or continue in next scene)

### Labels/Annotations
- **Position:** Near relevant visual element
- **Offset:** 20px from element edge
- **Font size:** 18–24px (Small caps)
- **Background:** Semi-transparent paper texture for readability

---

## Dynamic Safe Zone (Responsive)

For content repurposed across platforms:

```typescript
function getUniversalSafeZone(frameWidth: number, frameHeight: number) {
  // Conservative: intersection of all platform safe zones
  const aspectRatio = frameWidth / frameHeight;
  
  if (aspectRatio < 0.6) { // 9:16 or taller
    return {
      x: frameWidth * 0.08,
      y: frameHeight * 0.08,
      width: frameWidth * 0.84,
      height: frameHeight * 0.80,
    };
  } else if (aspectRatio < 0.8) { // 4:5
    return {
      x: frameWidth * 0.05,
      y: frameHeight * 0.05,
      width: frameWidth * 0.90,
      height: frameHeight * 0.90,
    };
  }
  // 16:9 or wider
  return {
    x: frameWidth * 0.05,
    y: frameHeight * 0.05,
    width: frameWidth * 0.90,
    height: frameHeight * 0.90,
  };
}
```

---

## QA Checklist (Before Final Render)

- [ ] All headlines within top safe zone
- [ ] All captions above platform-specific caption line
- [ ] No text within 54px of left/right edges
- [ ] No text within 96px of top/bottom (Reels)
- [ ] Handles/usernames not overlapping content
- [ ] Hashtags in caption area only
- [ ] Tested on: Instagram Reels, YouTube Shorts, TikTok preview
- [ ] Accessibility: Text contrast ≥ 4.5:1 on all backgrounds

---

## Platform-Specific Caption Line Y-Positions

| Platform | Frame Height | Caption Line Y | Notes |
|----------|--------------|----------------|-------|
| Instagram Reels | 1920 | 1344 | Bottom 30% reserved |
| Instagram Feed | 1350 | 1080 | Bottom 20% reserved |
| YouTube Shorts | 1920 | 1440 | Bottom 25% + UI |
| TikTok | 1920 | 1200 | Bottom 37% + heavy UI |

**Formula:** `captionLineY = frameHeight - bottomMargin - captionAreaHeight`

---

## Remotion Component: SafeZoneText
```tsx
// components/SafeZoneText.tsx
import { clampToSafeZone, getCaptionSafeY } from '../utils/safeZone';

interface SafeZoneTextProps {
  children: React.ReactNode;
  platform?: 'instagramReels' | 'instagramFeed' | 'youtubeShorts' | 'tiktok';
  type?: 'headline' | 'caption' | 'label';
  style?: React.CSSProperties;
}

export const SafeZoneText = ({ 
  children, 
  platform = 'instagramReels', 
  type = 'caption',
  style 
}: SafeZoneTextProps) => {
  const captionMaxY = getCaptionSafeY(platform);
  
  const baseStyle: React.CSSProperties = {
    position: 'absolute',
    maxWidth: '85%',
    left: '50%',
    transform: 'translateX(-50%)',
    ...style,
  };

  if (type === 'caption') {
    return (
      <div style={{ 
        ...baseStyle, 
        bottom: 150, // pixels above caption line
        maxWidth: '85%',
      }}>
        {children}
      </div>
    );
  }

  return <div style={baseStyle}>{children}</div>;
};
```
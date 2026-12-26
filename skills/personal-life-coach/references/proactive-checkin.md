# Proactive Random Check-in Pattern

A cron job that fires on a probabilistic schedule to initiate conversations with the user, rather than waiting for user-initiated coaching.

## When to Use

- User wants the agent to "check up on them" occasionally
- Frequency target: ~once every 2–3 weeks (not daily, not monthly)
- Content should vary: curiosity, reflection, challenge, acknowledgment
- Must be non-intrusive: silent on non-fire days, one-line on fire days

## Implementation

**Schedule**: Daily at fixed time (e.g., 10:00 IST)
**Mechanism**: Weighted random roll per run
**Probability**: ~0.07 (1/14.3) ≈ once per 2 weeks
**State**: Minimal JSON file tracking `last_checkin`, `last_checkin_time`, `next_probability`

```bash
# Core logic
prob=0.07
roll=$(awk -v p="$prob" 'BEGIN {srand(); print (rand() < p) ? 1 : 0}')
if [ "$roll" -eq 1 ]; then
  # fire
else
  exit 0  # silent = no delivery
fi
```

## Prompt Styles (Rotate Randomly)

| Style | Template | Example |
|-------|----------|---------|
| Curiosity | "What's one thing this week that felt like progress, even if small?" | — |
| Reflection | "If you looked back from next month, what would you want more time on?" | — |
| Challenge | "What's one assumption about your path worth testing?" | — |
| Acknowledgment | "No agenda. Just noting you're in the arena. What's live?" | — |

## State File Schema

```json
{
  "last_checkin": "2026-12-03",
  "last_checkin_time": "10:00",
  "next_probability": 0.07
}
```

## Tuning

- **More frequent**: Increase probability (0.1 = ~1/10 days)
- **Less frequent**: Decrease probability (0.03 = ~1/30 days)
- **Adaptive**: Adjust probability based on user response rate (track in engagement log)
- **Time-windowed**: Only roll during active hours (08:00–22:00)

## Pitfalls

- ❌ Fixed schedule (every Monday) — becomes expected, ignored
- ❌ Too frequent (daily) — becomes noise, user mutes
- ❌ Too rare (monthly) — user forgets system exists
- ❌ Same prompt every time — feels robotic, loses engagement
- ❌ No silent exit — cron delivers empty/placeholder messages
- ✅ Watchdog pattern: zero stdout = no delivery
- ✅ Random style rotation — keeps it fresh
- ✅ State persistence — survives reboots, tracks last fire

## Integration with Coaching Skill

When user responds to a proactive check-in, treat as "Coach me" mode entry:
1. Load `life-coach` skill
2. Run compact coaching loop (agree → listen → check fit → presence → minimal technique → support choice → review)
3. Log interaction in `state.json` → `engagement` → `proactive_responses`
4. Adapt future probability/style based on what worked
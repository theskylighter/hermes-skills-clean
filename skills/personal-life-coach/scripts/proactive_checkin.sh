#!/usr/bin/env bash
# Proactive check-in: fires randomly ~once every 2-3 weeks
# Runs daily, uses probability to decide whether to send
set -euo pipefail
export TZ=Asia/Kolkata

STATE_DIR="~/.hermes/scripts/life_coach"
STATE_FILE="$STATE_DIR/proactive_state.json"

# Initialize state if missing
if [ ! -f "$STATE_FILE" ]; then
  echo '{"last_checkin": null, "next_probability": 0.07}' > "$STATE_FILE"
fi

# ~1/14 to 1/21 chance per day = roughly once every 2-3 weeks
# Using 0.07 (1/14.3) as base probability
prob=$(jq -r '.next_probability' "$STATE_FILE")
roll=$(awk -v p="$prob" 'BEGIN {srand(); print (rand() < p) ? 1 : 0}')

if [ "$roll" -eq 1 ]; then
  # Fire the check-in
  today=$(date +%Y-%m-%d)
  now=$(date +%H:%M)
  
  # Pick a random check-in style
  styles=("curiosity" "reflection" "challenge" "acknowledgment")
  style=${styles[$RANDOM % ${#styles[@]}]}
  
  case $style in
    curiosity)
      msg="🤔 Random check-in: What's one thing this week that felt like progress, even if small?"
      ;;
    reflection)
      msg="🪞 Random check-in: If you looked back at this week from next month, what would you want to have spent more time on?"
      ;;
    challenge)
      msg="⚡ Random check-in: What's one assumption you're holding about your path that might be worth testing?"
      ;;
    acknowledgment)
      msg="👋 Random check-in: No agenda. Just noting you're in the arena. What's live for you right now?"
      ;;
  esac
  
  # Update state
  jq --arg d "$today" --arg t "$now" '.last_checkin=$d | .last_checkin_time=$t' "$STATE_FILE" > "$STATE_FILE.tmp" && mv "$STATE_FILE.tmp" "$STATE_FILE"
  
  echo "$msg"
else
  # Silent exit - no output = no delivery
  exit 0
fi

#!/usr/bin/env python3
"""
Scoring rubric for self-improving briefing agent.
Implements: +1 (link mattered) / +2 (correct decision) / -0.5 (false positive)
"""

import csv
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional

@dataclass
class HumanLabel:
    link_id: str
    label: str          # "signal" or "noise"
    decision: str       # "adopt" | "wait" | "ignore" | ""

@dataclass
class AgentPrediction:
    link_id: str
    label: str          # "signal" or "noise"
    decision: str       # "adopt" | "wait" | "ignore" | ""
    section: str        # "what_changed" | "who_disagrees" | "what_to_do"

def load_human_labels(csv_path: Path) -> Dict[str, HumanLabel]:
    """Load human-labeled ground truth from links.csv + decisions.csv"""
    labels = {}
    
    # Load links.csv (signal/noise labels)
    with open(csv_path) as f:
        reader = csv.DictReader(f)
        for row in reader:
            labels[row['link_id']] = HumanLabel(
                link_id=row['link_id'],
                label=row['label'].lower().strip(),
                decision=row.get('decision', '').lower().strip()
            )
    
    # Optionally enrich with decisions.csv
    decisions_path = csv_path.parent / "decisions.csv"
    if decisions_path.exists():
        with open(decisions_path) as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['link_id'] in labels:
                    labels[row['link_id']].decision = row['decision'].lower().strip()
    
    return labels

def load_agent_predictions(brief_path: Path) -> Dict[str, AgentPrediction]:
    """Parse agent's brief output and extract predictions by link ID"""
    predictions = {}
    current_section = ""
    
    with open(brief_path) as f:
        for line in f:
            line = line.strip()
            if line.startswith("### What Changed"):
                current_section = "what_changed"
            elif line.startswith("### Who Disagrees"):
                current_section = "who_disagrees"
            elif line.startswith("### What to Do"):
                current_section = "what_to_do"
            elif line.startswith("- [") and "]" in line:
                # Format: - [ID] Title — description. **Label**
                try:
                    id_part = line.split("[")[1].split("]")[0]
                    link_id = id_part.strip()
                    
                    # Determine label from section
                    if current_section in ("what_changed", "who_disagrees"):
                        label = "signal"
                    elif current_section == "what_to_do":
                        label = "signal"  # only signal items get decisions
                    else:
                        continue
                    
                    # Extract decision if present
                    decision = ""
                    if "**Adopt**" in line:
                        decision = "adopt"
                    elif "**Wait**" in line:
                        decision = "wait"
                    elif "**Ignore**" in line:
                        decision = "ignore"
                    
                    predictions[link_id] = AgentPrediction(
                        link_id=link_id,
                        label=label,
                        decision=decision,
                        section=current_section
                    )
                except (IndexError, ValueError):
                    continue
    
    return predictions

def score_run(human_labels: Dict[str, HumanLabel], 
              agent_preds: Dict[str, AgentPrediction]) -> Dict:
    """Compute score and detailed breakdown"""
    
    results = {
        "true_positives": 0,      # signal correctly identified
        "false_positives": 0,     # noise labeled as signal
        "false_negatives": 0,     # signal labeled as noise
        "true_negatives": 0,      # noise correctly ignored
        "correct_decisions": 0,   # decision matches human
        "wrong_decisions": 0,     # decision mismatches
        "missing_decisions": 0,   # signal item but no decision
        "details": []
    }
    
    all_link_ids = set(human_labels.keys()) | set(agent_preds.keys())
    
    for link_id in all_link_ids:
        human = human_labels.get(link_id)
        agent = agent_preds.get(link_id)
        
        detail = {"link_id": link_id}
        
        if human and agent:
            # Both exist - compare
            if human.label == "signal" and agent.label == "signal":
                results["true_positives"] += 1
                detail["outcome"] = "TP"
                
                # Check decision
                if human.decision and agent.decision:
                    if human.decision == agent.decision:
                        results["correct_decisions"] += 1
                        detail["decision"] = "correct"
                    else:
                        results["wrong_decisions"] += 1
                        detail["decision"] = f"wrong (human={human.decision}, agent={agent.decision})"
                elif human.decision and not agent.decision:
                    results["missing_decisions"] += 1
                    detail["decision"] = "missing"
                    
            elif human.label == "noise" and agent.label == "signal":
                results["false_positives"] += 1
                detail["outcome"] = "FP"
                
            elif human.label == "signal" and agent.label == "noise":
                results["false_negatives"] += 1
                detail["outcome"] = "FN"
                
            else:  # both noise
                results["true_negatives"] += 1
                detail["outcome"] = "TN"
                
        elif human and not agent:
            # Human labeled, agent missed entirely
            if human.label == "signal":
                results["false_negatives"] += 1
                detail["outcome"] = "FN_missed"
            else:
                results["true_negatives"] += 1
                detail["outcome"] = "TN_missed"
                
        elif agent and not human:
            # Agent predicted something human didn't label
            if agent.label == "signal":
                results["false_positives"] += 1
                detail["outcome"] = "FP_unlabeled"
            else:
                detail["outcome"] = "TN_unlabeled"
        
        results["details"].append(detail)
    
    # Calculate score
    score = (results["true_positives"] * 1 +
             results["correct_decisions"] * 2 -
             results["false_positives"] * 0.5)
    
    max_possible = (sum(1 for h in human_labels.values() if h.label == "signal") * 1 +
                    sum(1 for h in human_labels.values() if h.label == "signal" and h.decision) * 2)
    
    results["score"] = score
    results["max_score"] = max_possible
    results["percentage"] = (score / max_possible * 100) if max_possible > 0 else 0
    results["total_human_signal"] = sum(1 for h in human_labels.values() if h.label == "signal")
    results["total_agent_signal"] = sum(1 for a in agent_preds.values() if a.label == "signal")
    
    return results

def print_report(results: Dict):
    print(f"\n{'='*50}")
    print(f"SCORING REPORT")
    print(f"{'='*50}")
    print(f"Score: {results['score']:.1f} / {results['max_score']} ({results['percentage']:.1f}%)")
    print(f"\nBreakdown:")
    print(f"  True Positives (signal✓):      {results['true_positives']}")
    print(f"  False Positives (noise→signal): {results['false_positives']}")
    print(f"  False Negatives (signal→noise): {results['false_negatives']}")
    print(f"  True Negatives (noise✓):       {results['true_negatives']}")
    print(f"\nDecisions:")
    print(f"  Correct decisions:             {results['correct_decisions']}")
    print(f"  Wrong decisions:               {results['wrong_decisions']}")
    print(f"  Missing decisions:             {results['missing_decisions']}")
    print(f"\nCoverage:")
    print(f"  Human signal items:            {results['total_human_signal']}")
    print(f"  Agent signal items:            {results['total_agent_signal']}")
    
    # Show mismatches
    print(f"\n{'='*50}")
    print(f"MISMATCHES (for trace documentation)")
    print(f"{'='*50}")
    for d in results["details"]:
        if d["outcome"] in ("FP", "FN", "FP_unlabeled", "FN_missed") or \
           d.get("decision", "").startswith("wrong") or \
           d.get("decision") == "missing":
            print(f"  [{d['link_id']}] {d['outcome']} - {d.get('decision', '')}")

def main():
    if len(sys.argv) < 3:
        print("Usage: score.py <human_labels.csv> <agent_brief.md>")
        sys.exit(1)
    
    human_csv = Path(sys.argv[1])
    brief_md = Path(sys.argv[2])
    
    if not human_csv.exists():
        print(f"Error: {human_csv} not found")
        sys.exit(1)
    if not brief_md.exists():
        print(f"Error: {brief_md} not found")
        sys.exit(1)
    
    human_labels = load_human_labels(human_csv)
    agent_preds = load_agent_predictions(brief_md)
    results = score_run(human_labels, agent_preds)
    print_report(results)
    
    # Exit code based on threshold
    if results["percentage"] >= 95:
        print(f"\n✅ THRESHOLD MET: {results['percentage']:.1f}% >= 95%")
        sys.exit(0)
    else:
        print(f"\n❌ BELOW THRESHOLD: {results['percentage']:.1f}% < 95%")
        sys.exit(1)

if __name__ == "__main__":
    main()
"""One card ID per physical card, shared by the pipeline, reports and reminders.

The registry is data/cards_registry.json. `aliases` lists every other ID a card has
been stored under: ICICI prints 5665 (a statement serial) where the card ends 5939.
"""

import json
from pathlib import Path
from typing import Dict, Optional

REGISTRY_PATH = Path(__file__).resolve().parent.parent / "data" / "cards_registry.json"


def load_registry() -> Dict[str, dict]:
    return json.loads(REGISTRY_PATH.read_text())


def canonical_card_id(card_id: str, registry: Optional[Dict[str, dict]] = None) -> str:
    registry = registry or load_registry()
    if card_id in registry:
        return card_id
    for cid, card in registry.items():
        if card_id in card.get("aliases", []):
            return cid
    return card_id


def resolve_card_id(bank: str, last4: Optional[str]) -> str:
    """Card ID for a parsed statement.

    When the statement hides the number and the bank has exactly one registered card,
    that card is used; otherwise the ID stays explicit about being unknown.
    """
    registry = load_registry()
    if last4:
        cid = canonical_card_id(f"{bank}_{last4}", registry)
        if cid in registry:
            return cid
        for known, card in registry.items():
            if card["bank"] == bank and (last4.endswith(card["last4"]) or card["last4"].endswith(last4)):
                return known
        return cid
    same_bank = [cid for cid, card in registry.items() if card["bank"] == bank]
    return same_bank[0] if len(same_bank) == 1 else f"{bank}_unknown"


def card_name(card_id: str) -> str:
    card = load_registry().get(card_id)
    return f"{card['name']} ••{card['last4']}" if card else card_id

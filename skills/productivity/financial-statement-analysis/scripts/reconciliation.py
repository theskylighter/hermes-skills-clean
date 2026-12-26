"""Compare what was parsed with what the statement prints about itself.

reconciled  every available check agrees (within ₹1)
mismatch    at least one check fails
unverified  the statement's totals are not available, so nothing can be claimed
"""

from typing import Any, Dict, Optional

TOLERANCE = 1.0


def reconcile(debits: float, credits: float, meta: Dict[str, Any]) -> Dict[str, Any]:
    total_due: Optional[float] = meta.get("total_due")
    previous: Optional[float] = meta.get("previous_balance")
    purchases: Optional[float] = meta.get("stated_purchases")
    fees = meta.get("fees") or 0.0

    computed_due = None
    diffs = []
    if purchases is not None:
        diffs.append(("purchases", round(debits - purchases, 2)))
    if total_due is not None and previous is not None:
        computed_due = round(previous + debits + fees - credits, 2)
        diffs.append(("total due", round(computed_due - total_due, 2)))

    if not diffs:
        missing = "total due" if total_due is None else "previous balance"
        return {"status": "unverified", "computed_due": None, "difference": None,
                "note": f"{missing} not available from the statement"}

    worst = max(diffs, key=lambda d: abs(d[1]))
    ok = abs(worst[1]) < TOLERANCE
    return {"status": "reconciled" if ok else "mismatch", "computed_due": computed_due,
            "difference": worst[1],
            "note": "" if ok else f"parsed {worst[0]} differs by {worst[1]:+.2f}"}

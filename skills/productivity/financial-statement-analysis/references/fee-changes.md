# Upcoming Fee Changes Reference

Extracted from statement "Important Messages" sections. Update after each statement analysis.

---

## SBI Card (Effective Dates Noted)

### Transportation Fee (Effective Dec 1, 2026)
- **Fee**: 1% of transaction amount
- **Applies to**: Transportation transactions (MCCs 4111, 4784, 4131)
- **Threshold**: Only on transactions exceeding ₹30,000 per billing cycle
- **Source**: Statement dated Nov 20, 2026

### Fuel Surcharge (Effective Dec 1, 2026)
- **Fee**: 1% of total fuel spends
- **Applies to**: Fuel transactions (MCCs 5172, 5541, 5542, 5983)
- **Threshold**: Only if total fuel transactions in billing cycle exceed ₹50,000
- **Source**: Statement dated Nov 20, 2026

### Education Payments (Effective Nov 1, 2025)
- **Fee**: 1% of transaction amount
- **Applies to**: Education payments made through third-party apps
- **Exemption**: Payments made directly to colleges/schools via their websites or POS machines
- **Source**: Statement dated Nov 20, 2026

### Wallet Loads (Effective Nov 1, 2025)
- **Fee**: 1% of transaction amount
- **Applies to**: Every wallet load transaction exceeding ₹1,000
- **Source**: Statement dated Nov 20, 2026

### Cheque Processing Fee (Effective Sep 15, 2025)
- **Fee**: ₹200 per cheque
- **Applies to**: Outstanding payments made via cheque
- **Exemption**: SBI Card Unnati, SBI Card Vyapaar Unnati, SBI Card Krishak Unnati
- **Alternative**: Digital channels (UPI, BBPS, NEFT) remain free
- **Source**: Statement dated Nov 20, 2026

### Reward Points Redemption Cap (Effective Apr 1, 2026)
- **Cap**: 60,000 points per month for statement credit
- **Increments**: Only in multiples of 4,000 points
- **Source**: Statement dated Nov 20, 2026

---

## ICICI Amazon Pay Card

### Current Fee Structure (from MITC)
- **Joining Fee**: ₹499 (waived on spends)
- **Annual Fee**: ₹499 (waived on ₹1L+ spends)
- **Finance Charges**: 3.5%/month (42% p.a.) on revolving credit
- **Cash Advance**: 2.5% (min ₹500) + finance charges from day 1
- **Late Payment**: ₹100-₹1,300 based on outstanding
- **Overlimit**: 2.5% of overlimit amount (min ₹600)
- **Foreign Currency Markup**: 3.5% (varies by card variant)

### Amazon Pay Cashback (Current)
- **Prime Members**: 5% on Amazon.in, 2% on partner merchants, 1% elsewhere
- **Non-Prime**: 3% on Amazon.in, 2% on partner merchants, 1% elsewhere
- **No cap** on cashback earnings

### Upcoming Changes to Monitor
- Check ICICI MITC quarterly: https://www.icicibank.com/managed-assets/docs/personal/cards/tc-for-amazon-pay-credit-card.pdf
- Watch for: wallet load fees, fuel surcharge changes, international markup revisions

---

## Slice Card

### Current Fee Structure
- **Joining Fee**: ₹0
- **Annual Fee**: ₹0
- **Finance Charges**: Average daily reducing balance method
- **Late Fee**: Structured schedule based on outstanding balance
- **Foreclosure Charge**: For early closure of sliced transactions
- **Cash Withdrawal**: Not available (no cash limit allocated per statement)

### Upcoming Changes to Monitor
- Check Slice MITC: https://slice.bank.in/ccmitc/
- Watch for: UPI transaction fees, late fee schedule changes, interest rate revisions

---

## General Monitoring Checklist

### Per Statement Review
- [ ] Check "Important Messages" section for new fees
- [ ] Verify finance charges match expected rates
- [ ] Confirm reward points/cashback earned correctly
- [ ] Check for new MCC-based fee categories
- [ ] Note any changes to late payment structure

### Quarterly Deep Dive
- [ ] Download latest MITC from each bank website
- [ ] Compare with previous version (diff)
- [ ] Update `references/fee-changes.md` with new findings
- [ ] Adjust card optimization logic if reward rates change

### Annual Review
- [ ] Review all card annual fees vs. spend thresholds
- [ ] Evaluate if card portfolio needs optimization
- [ ] Check for new card launches with better rewards
- [ ] Update `data/cards/*_benefits.yaml` with current rates

---

## Fee Change Impact on Analysis

### Wallet Loads (Critical)
- **Current**: ICICI Amazon Pay wallet loads lose 5%/3% cashback
- **Risk**: SBI/ICICI may add 1% fee on loads >₹1,000
- **Action**: Flag every wallet load transaction in insights
- **Optimization**: Recommend direct card payment on Amazon.in

### Fuel Surcharge
- **Current**: 1% fee on fuel >₹50k/cycle (SBI, effective Dec 2026)
- **Impact**: Low for typical student spend (<₹5k/month)
- **Monitor**: Track monthly fuel spend per card

### Transportation
- **Current**: 1% fee on transport >₹30k/cycle (SBI, effective Dec 2026)
- **Impact**: RedBus, Uber, Ola, IRCTC transactions
- **Monitor**: Track monthly transport spend per card

### Education Payments
- **Current**: 1% fee on third-party app payments (SBI, effective Nov 2025)
- **Exemption**: Direct college website payments
- **Action**: Flag education category transactions

---

## Tracking Template

When a new fee is discovered, add entry:

```markdown
### [Bank] - [Fee Name] (Effective [Date])
- **Fee**: [X% or ₹X]
- **Applies to**: [Description + MCC codes if available]
- **Threshold**: [Minimum spend/transaction to trigger]
- **Exemptions**: [If any]
- **Source**: [Statement date / MITC version / notification]
- **Impact on Analysis**: [How to flag in insights]
- **Optimization**: [Recommended user action]
```

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-11-23 | Initial extraction from Nov 2026 statements |
| | | SBI: Transport, Fuel, Education, Wallet, Cheque, Rewards cap |
| | | ICICI: Current structure documented |
| | | Slice: Current structure documented |
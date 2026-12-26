# Merchant → Category Mapping

Maintain this table for consistent categorization across statements.

---

## Food & Dining
- `SWIGGY_FOOD` → Food Delivery
- `ROOP_SAGAR_FOOD` → Food/Dining (mess/canteen)
- `GVD_SONIS_CAFE` → Food/Dining (cafe/restaurant)
- `MS_CHINA_TOWN` → Food/Dining (restaurant)
- `KRIYANSH_ICE_CREAM` → Food/Dining (dessert)
- `BANKEY_BIHARI_CO` → Food/Dining or Shopping (context-dependent)

## Groceries
- `BLINKIT` → Groceries
- `AMAZON_GROCERY` → Groceries
- `AMAZON PAY IN GROCERY` → Groceries

## Shopping
- `AMAZON_ECOMMERCE` → Shopping
- `AMAZON_PAY` → Shopping
- `ROYAL_EMPIRE` → Shopping
- `BOOKMYSHOW` → Entertainment
- `BOOK MY SHOW SMART G MUMBAI IN` → Entertainment

## Travel
- `REDBUS` → Travel
- `REDBUS Bangalore IN` → Travel
- `THE_RJ34_RIDER` → Transport

## Wallet Loads
- `AMAZON_PAY_WALLET_LOAD` → Wallet Load
- `AMAZON PAY WALLET LOAD BANGALORE IN` → Wallet Load

## Subscriptions
- `OPENAI_CHATGPT` → Subscriptions
- `OPENAI *CHATGPT SUBSCR OPENAI.COM CA` → Subscriptions
- `GOOGLE_PLAY` → Subscriptions
- `GOOGLE CLOUD MUMBAI IN` → Subscriptions
- `GOOGLE PLAY MUMBAI IN` → Subscriptions

## Services
- `SHARDA_INFRA` → Services
- `SHARDA INFRASTRUCTURE` → Services

## Personal Transfers
- `BUNTY_SAINI` → Personal Transfer
- `KAMAL_JONWAL` → Personal Transfer
- `BANKEY_BIHARI_CO` (small amounts) → Personal Transfer

---

## Update Rules
- Add new merchants after each statement analysis
- Keep canonical names UPPER_SNAKE_CASE
- Map to one of the standard categories
- Note ambiguity with comments

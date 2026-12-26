# Dataview Queries for Places Wishlist

Add these to the wishlist file for quick filtering:

```dataview
LIST WHERE type = "international" AND budget < 100000
```

```dataview
LIST WHERE type = "domestic" AND tags.contains("adventure")
```

```dataview
TABLE name, country, budget, status
WHERE type = "international"
SORT budget ASC
```

```dataview
LIST WHERE status = "visited"
```

## YAML Frontmatter Per Item

```yaml
---
name: "Curious Life Coffee Roasters"
type: "cafe"
city: "Jaipur"
country: "India"
rank: 39
source: "marathasoul APAC Top 100"
status: "planned"
tags: ["coffee", "specialty"]
---
```
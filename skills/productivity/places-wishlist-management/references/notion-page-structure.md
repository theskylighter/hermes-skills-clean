# Notion Page Structure for Extraction

Expected layout in the shared Notion page:

```
### Places to go
  <details>
    <summary>Domestic</summary>
    - Manali, solang
    - Kashmir
    - Kerala
    - Paragliding in Bir
    - Goa
  </details>
  <details>
    <summary>INTERNATIONAL</summary>
    <details>
      <summary>🇻🇳 Ho Chi Minh City (₹45K–70K)</summary>
      ...details...
    </details>
    <details>
      <summary>🇹🇭 Bangkok (₹50K–80K)</summary>
      ...
    </details>
    ...
  </details>
```

## Extraction Logic

1. Find `<summary>Domestic</summary>` → extract bullets until `</details>`
2. Find `<summary>INTERNATIONAL</summary>` → find nested `<summary>` tags for each destination
3. Clean: strip images (`![...](...)`), HTML tags, emoji flags
4. Normalize: lowercase, trim for deduplication

## Page ID

`1de52a9c-5a3d-80e6-bf54-cdf27d61dc3d` (user's "My Dreams/Wants/Needs" page)
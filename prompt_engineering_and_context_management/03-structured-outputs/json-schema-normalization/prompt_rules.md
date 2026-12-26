# Invoice extraction prompt

Extract exactly `invoice_date`, `email`, and `total`.

- `invoice_date`: extract only an explicitly identified invoice date; return `YYYY-MM-DD`; return `null` if absent or ambiguous.
- `email`: extract only an explicitly identified customer email; trim surrounding whitespace and lowercase it; return `null` if absent or ambiguous.
- `total`: extract only an amount associated with a label such as `Total`, `Invoice Total`, or `Amount Due`. Never substitute subtotal, tax, or line-item amounts. Return a JSON number; return `null` if absent or ambiguous.

Return one JSON object only. Include all three properties, do not invent values or add properties, and follow `schema.json`.

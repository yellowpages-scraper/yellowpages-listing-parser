# Data dictionary

The output is a JSON array. Each item comes from one supported business node in a local HTML document. `null` means a value is absent, empty, or unsupported; it does not mean the field was verified to be absent from the business.

| Field | JSON type | Source / handling |
| --- | --- | --- |
| `name` | string | Nonempty Schema.org `name`, trimmed. Required for a row. |
| `types` | array of strings | Supported `@type` values in input order. Schema.org URLs and `schema:` prefixes become short names. |
| `id` | string or null | Trimmed JSON-LD `@id`. The first eligible node with an exact repeated ID wins within one input. The ID may be relative and is not checked for stability. |
| `address.street` | string or null | String `address.streetAddress`. |
| `address.city` | string or null | String `address.addressLocality`. |
| `address.region` | string or null | String `address.addressRegion`. |
| `address.postal_code` | string or null | String `address.postalCode`; leading zeros are preserved. Numeric inputs are not coerced. |
| `address.country` | string or null | String `address.addressCountry`; not converted to a country code. |
| `website` | string or null | Business `url`, limited to absolute HTTP(S) URLs with a hostname and no embedded username. It is not opened or verified. |

A flat JSON-LD object, list, or `@graph` is supported. This is not a general JSON-LD processor: it does not resolve remote contexts, aliases, `@id` references, inherited types beyond the built-in allowlist, address arrays, or language objects. It does not extract contact details, review text, ratings, hours, captured dates, or geographical coordinates. Business names are never used as unique identifiers.

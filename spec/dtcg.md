# Shared design tokens

BRANDX 1.0 uses a constrained profile of the DTCG 2025.10
[Format](https://www.designtokens.org/tr/2025.10/format/) and
[Color](https://www.designtokens.org/tr/2025.10/color/) reports. These reports
define value semantics. The restrictions below define what a BRANDX reader
must accept. A file can be valid in a general DTCG tool and fall outside this
profile.

## Referencing tokens from a brand kit

Store each token document at `tokens/<slug>.tokens.json`. Use a lowercase slug
matching `[a-z][a-z0-9]*(-[a-z0-9]+)*` with at most 64 characters. Declare the
part as `application/design-tokens+json`, the type recommended by DTCG. A check
of the [IANA registry](https://www.iana.org/assignments/media-types/) on
2026-12-23 found no entry for that name.

A token reference in Core or an extension is a case-sensitive string containing
the exact package path, one `#`, then the names from the document root to the
token, separated by dots. The following Core entry binds a role to one color.

```json
{ "role": "foreground", "token": "tokens/brand.tokens.json#palette.ink" }
```

Look up the declared token part by path. Traverse each name as an object key,
resolve aliases within that document, then compare the resolved type with the
field's required type. A group, missing part, missing token or type mismatch is
an error. Never decode percent escapes, fetch a URL or search other documents
by name. Two parts can have the same token path. Their full references are
distinct.

Use the same full reference everywhere a value has the same meaning. A motion
preset and a video transition can both use
`tokens/brand.tokens.json#motion.fast`. Keep rules, licensing, assets, print
formulas and animation sequences in the relevant BRANDX parts.

## Documents and aliases

A document is a nonempty group. Each child is a nonempty group or a token.
Names must match `[A-Za-z0-9_-]+`. Each token has exactly one of `$value` and
`$ref`. Both groups and tokens may carry `$description` (string),
`$deprecated` (boolean or string) and `$type` (one of the types below).
Other reserved properties, including `$root`, `$extends` and `$extensions`,
are outside this profile. A token cannot contain child tokens.

A kit may contain up to 16,384 tokens across all documents. Each token's full
BRANDX reference, each local alias string and each pointer must fit within
1,024 characters. The general JSON limits also apply.

Resolve local references as follows.

1. Index tokens by path before evaluating them. A token's own `$type` takes
   precedence over the nearest ancestor group's `$type`. A token with neither
   must obtain its type from a reference. Never infer type from a literal.
2. A string such as `"{palette.ink}"` selects a complete token's `$value`.
   Curly braces are reserved for these exact aliases in values. String
   interpolation and property access inside braces are invalid.
3. A local [JSON Pointer](https://www.rfc-editor.org/rfc/rfc6901) such as
   `{"$ref":"#/palette/ink/$value"}` selects the same value. Use literal
   slash-separated names. A pointer may continue below `$value` to a literal
   number in the source JSON, for example
   `#/palette/ink/$value/components/0`. Use zero-based decimal array indices
   without leading zeros. Such a target has type `number`. A pointer cannot
   traverse through an alias, select metadata or refer to another document.
   In a value position, the pointer object has exactly one key. A token using
   `$ref` instead of `$value` can be addressed from Core and extensions, but
   has no `$value` for another local alias to select.
4. Resolve all dependencies, including references in composite fields. Reject
   any cycle at token level, even a self-reference to a numeric component.
   Reject invalid references and any conflict between a reference's type and
   the type required at its use site. Check unused tokens too.
5. Keep references intact when saving. Resolve by sharing cached results so a
   chain of references does not cause repeated data expansion.

For example, both `semantic.text` and `palette.ink` resolve to a color, while
`red` resolves to a number.

```json
{
  "palette": {
    "$type": "color",
    "ink": { "$value": { "colorSpace": "srgb", "components": [0.08, 0.14, 0.24] } }
  },
  "semantic": { "text": { "$value": "{palette.ink}" } },
  "red": { "$type": "number", "$ref": "#/palette/ink/$value/components/0" }
}
```

## Value profile

The table describes literal values. A whole value or any typed composite
field may instead reference a token of the exact type. Object fields are
required unless marked optional. No extra fields are permitted. Arrays are
nonempty. Numbers must be finite. For primitive numeric fields within
colors and measurements, use a literal or a local numeric pointer.

| Type | Accepted value |
| --- | --- |
| `color` | `colorSpace` and three `components` per Color §4.2, including its ranges and the `"none"` keyword. Optional `alpha` in [0, 1] defaults to 1. Optional `hex` is a six-digit fallback with a leading `#`. |
| `dimension` | Numeric `value` with `unit` of `px` or `rem`. |
| `duration` | Nonnegative numeric `value` with `unit` of `ms` or `s`. |
| `fontFamily` | A nonblank literal name or an ordered list of such names. |
| `fontWeight` | Number in [1, 1000] or one of the case-sensitive keywords in Format §8.4. |
| `number` | A JSON number. |
| `cubicBezier` | Four literal numbers in x, y, x, y order. Both x coordinates lie in [0, 1]. |
| `strokeStyle` | A Format §9.3.1 keyword or an object with `dashArray` of dimensions and `lineCap` of `butt`, `round` or `square`. |
| `border` | `color` (color), `width` (dimension) and `style` (strokeStyle). |
| `transition` | `duration` and `delay` (durations), `timingFunction` (cubicBezier). |
| `typography` | `fontFamily` and `fontWeight` of the same named types, `fontSize` and `letterSpacing` (dimensions), `lineHeight` (number multiplier). |
| `shadow` | One layer or an array of single layers. A layer contains `color`, dimensions `offsetX`, `offsetY`, `blur`, `spread` and optional boolean `inset`. Layer aliases must resolve to one object. |
| `gradient` | Array of explicit stop objects. Each has a `color` and a numeric `position` in [0, 1]. Use references in the fields, never for a whole stop. |

The [Fold Studio document](../examples/studio/tokens/brand.tokens.json)
exercises all 13 types. The [reference checker](../tools/tokens.py) validates
the profile offline, including cross-field type constraints and alias cycles.

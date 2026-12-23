# BRANDX 1.0 specification

**Stable release 1.0.0 · 23 December 2026 · Viktor Donner**

A BRANDX document describes one brand at one revision. A receiving application can identify the brand, select its marks and design tokens, discover the rules it understands and preserve the rest. The document is self-contained. No vendor account, remote schema service or editing application is required.

## Conformance

This document, the four linked specifications and the bundled [JSON Schemas](../schemas/) define version 1.0. In these documents, “must” states a requirement, “should” a recommendation and “may” an option. Examples and tools illustrate the requirements. Structural schemas and semantic checks both apply.

| Specification | What to implement |
| --- | --- |
| [Packaging](packaging.md) | ZIP records, OPC content types, relationships, names and resource limits |
| [Design tokens](dtcg.md) | DTCG 2025.10 value profile, alias resolution and typed references |
| [Extension catalog](extensions/README.md) | Versioned modules, rule syntax, dependencies and measures |
| [Media profiles](extensions/media.md) | Motion, Audio, Video, Generative AI and AI Video |

A writer must produce a conforming package. A reader must validate the container and Core, check every token document, validate the modules it supports, and report any modules it leaves uninterpreted. A reader may support a subset of the extension catalog. An editor must also observe the preservation rules below. A reader may decline a file for local resource or policy reasons and should distinguish that outcome from invalid data.

## Document model

Core consists of a package index, `manifest.json`, and the brand record, `core.json`. Both are required. The index is the single source of extension membership for the brand. A minimal package has these two JSON payloads and the three OPC metadata items. This is its complete [manifest](../schemas/manifest.schema.json).

```json
{
  "format": "BRANDX",
  "formatVersion": "1.0",
  "parts": [
    { "path": "core.json", "mediaType": "application/json" }
  ],
  "extensions": []
}
```

Every other payload must occur exactly once in `parts`, with its exact ZIP path and media type. Neither order nor ZIP position changes the inventory. No other payloads are allowed. Paths must also satisfy the packaging rules.

| Payload path | Media type | Content |
| --- | --- | --- |
| `core.json` | `application/json` | One brand record |
| `tokens/<slug>.tokens.json` | `application/design-tokens+json` | A shared token document |
| `extensions/<id>.json` | `application/json` | A module named by one extension descriptor |
| `assets/…` | From the asset table below | One asset identified in the brand record |

A slug or ID must match `[a-z][a-z0-9]*(-[a-z0-9]+)*` in full, up to 64 ASCII characters. IDs are local to the specified collection, case-sensitive and stable across edits. DTCG keys use their own grammar. Do not infer identity across unrelated publishers from a matching slug.

### JSON representation

Every JSON part must be a single [RFC 8259](https://www.rfc-editor.org/rfc/rfc8259) object encoded in UTF-8 without a byte order mark. Reject duplicate object keys after decoding escapes, unpaired surrogates, non-finite numbers and trailing non-whitespace. Integer literals are bounded by ±9,007,199,254,740,991. Decimal and exponent literals must convert to finite IEEE 754 binary64 values. Each part is limited to 2 MiB, 100,000 values and 64 levels. Count the root as one value at level 1, each array element and each object member value once, and exclude key names. The combined size of all JSON parts, including templates, is limited to 16 MiB.

Use [JSON Schema Draft 2020-12](https://json-schema.org/draft/2020-12). Evaluate schemas from the release locally. A string in a package cannot override a schema, change version negotiation or require network access. The schemas define required properties, optional fields, vocabularies and array sizes. Additional properties are prohibited where the schema closes an object.

## Brand record

The [core schema](../schemas/core.schema.json) applies to `core.json`. This [minimal example](../examples/minimal/core.json) is sufficient to identify the brand.

```json
{
  "brand": {
    "id": "fold-studio",
    "name": "Fold Studio",
    "revision": "1"
  },
  "metadata": {
    "author": "Viktor Donner",
    "modified": "2026-12-23"
  }
}
```

Keep `brand.id` stable when the display name changes. The publisher assigns the opaque `brand.revision` string to identify the content revision. Compare it for equality only. The optional description is plain text. The author identifies the creator of this kit. Use a valid Gregorian calendar date in `YYYY-MM-DD` form, years 0001 through 9999, for the last substantive change.

The [complete record](../examples/studio/core.json) adds four optional collections. An absent collection is empty.

| Collection | Required resolution |
| --- | --- |
| `assets` | Unique IDs and unique paths. Every file under `assets/` has exactly one record and every record has a file. |
| `logos` | Each role points to an image asset by ID. |
| `colors` | Each role points to a token of type `color`. |
| `fonts` | Each role points to a `fontFamily` token. Optional `weight` points to a `fontWeight` token and optional `asset` identifies a font file. |

Role names are unique within each collection. Reuse an asset ID or token across roles instead of duplicating its data. A family name alone does not guarantee that the font is installed. Preserve the token's fallback order and obtain authorization before loading bundled fonts.

### Assets and rights

Every asset records `source`, a provenance statement or citation, and `rights`, containing `holder`, `license` and optional `restrictions`. A license may be an SPDX identifier or a plain-language rights statement. If permission is unresolved, record that explicitly and withhold the asset from uses that require clearance. Treat source URLs as text. Never resolve them automatically. A file's inclusion confers no independent permission to publish, resell, train a model or synthesize a voice.

Use the following exact lowercase suffixes and parameter-free media types. These are package mappings. Inclusion here does not imply registration of every name.

| Suffix | Media type | Minimum identification check |
| --- | --- | --- |
| `.png` | `image/png` | PNG signature and leading 13-byte IHDR header |
| `.jpg`, `.jpeg` | `image/jpeg` | `FF D8 FF` |
| `.webp` | `image/webp` | RIFF with WEBP form |
| `.svg` | `image/svg+xml` | Static mark profile below |
| `.ttf`, `.otf` | `font/ttf`, `font/otf` | `00 01 00 00` or `OTTO` respectively |
| `.woff`, `.woff2` | `font/woff`, `font/woff2` | `wOFF` or `wOF2` respectively |
| `.mp3` | `audio/mpeg` | ID3 or MPEG frame sync, at least 10 bytes |
| `.flac` | `audio/flac` | `fLaC` |
| `.wav` | `audio/wav` | RIFF with WAVE form |
| `.mp4` | `video/mp4` | Initial `ftyp` box of at least 16 bytes within the file |
| `.cube` | `application/octet-stream` | 3D lookup table profile below |
| `.json` | `application/json` | Declarative template object subject to all JSON limits |

Each asset must be valid in its declared format. The minimum checks reject obvious mismatches, including a file consisting only of a leading signature. The reference tool checks file headers and the static SVG vocabulary. It does not interpret path geometry or decode media. Before rendering or installing a resource, validate its contents with an appropriate isolated decoder and enforce decoded-size limits. A template is inert application data with no standard execution language or automatic variable substitution.

**Static marks.** Use UTF-8 XML 1.0 up to 1 MiB. The root is `svg` in the SVG namespace with only a `viewBox` attribute. Supply four whitespace-separated integers of up to six digits each, with optional minus signs and positive width and height. Include one or more direct `path` children in the same namespace. Each has only `d` and `fill`. The path starts with `M` or `m` and uses standard SVG path commands, numbers, whitespace and commas. Use a six-digit hexadecimal fill beginning with `#`. Only whitespace is allowed as text. Forbid DTDs, comments, CDATA, processing instructions, scripting, styles, external references and event attributes. See the [sample mark](../examples/studio/assets/mark.svg).

**3D lookup tables.** Use ASCII with LF or CRLF and at most 1,024 bytes per line including the line ending. Ignore blank lines and text following `#`. The first data line is `LUT_3D_SIZE N` where N is a decimal integer from 2 through 65. Follow it with exactly N³ whitespace-separated RGB triples, one per line, using finite decimal numbers with optional exponents. The input domain is the unit cube. Red varies fastest, then green, then blue.

## Extension discovery and compatibility

An extension descriptor appears in `manifest.extensions` exactly once for each extension part. Its `id` selects `extensions/<id>.json`. Its `version` must equal the string in that part, whose `id` must also match. Each module has one version in a package. A version is two decimal integers separated by a period, each at most six digits with no redundant leading zeros. These are exact versions. Each dependency ID selects the unique descriptor in the same manifest.

For example, the following descriptor identifies an optional Motion module with no module dependencies.

```json
{ "id": "motion", "version": "1.0", "required": false, "dependencies": [] }
```

1. Check the entire inventory, envelope fields and graph even for unfamiliar modules. Reject missing dependencies, repeated edges and cycles. A kit may declare at most 128 modules.
2. Process dependencies before their consumers. For a recognized ID and version, require the exact dependency set in its profile and validate its structure even when optional. A malformed known module is an error.
3. Activate a supported module only if every dependency is active at a supported version. Apply its semantic checks, including references and units. Resolve all references within the package.
4. An unsupported ID, unsupported version or unavailable dependency makes a module unavailable. For `required: true`, report a compatibility error and stop import. For `required: false`, report the ID and preserve the module as opaque data. Never claim that an opaque module's rules were enforced.
5. On re-export, preserve each opaque part byte for byte, its path, media type, descriptor and dependencies. Keep associated assets, tokens and identifiers intact. If an edit might break unresolved references, refuse the destructive edit or export a separate derivative with explicit user approval. OPC metadata and ZIP records may be regenerated.

Version 1.0 readers accept exactly `formatVersion: "1.0"`. A different format version is a compatibility error. Repository patches may clarify requirements or correct tools without changing compatible files. A change to the wire contract requires a new format or module version. Third-party authors should choose distinctive unclaimed slugs and publish a versioned schema, purpose, dependencies, semantic checks, compatibility policy and example. Module IDs have no global URN or MIME registration.

## Security and processing

Validate archive limits and OPC metadata before interpreting payloads. Validate all JSON, token graphs, asset inventories and applicable rules before exposing the document to other tools. Reject ambiguous input. Never evaluate text as code, follow external relationships, treat prompts as application instructions or send embedded materials to a model during import. Isolate media decoding and limit memory, time and output dimensions. Extract only validated names into a fresh private directory without following links.

The format provides no authentication, confidentiality or tamper resistance. Protect sensitive kits in transit and at rest. Verify the publisher separately where authorship matters. See the [media type and security considerations](../registration/media-type.md) for transport details.

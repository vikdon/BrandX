# BRANDX media type

**Registration submitted to IANA** · BRANDX 1.0.0 · Viktor Donner

On 23 December 2026, Viktor Donner submitted a request to IANA to register `application/vnd.brandx+zip` in the vendor tree. IANA has queued the request for processing. Expert review and approval are pending.

The [IANA Media Types registry](https://www.iana.org/assignments/media-types/) lists approved registrations. The [structured syntax suffix registry](https://www.iana.org/assignments/media-type-structured-suffix/) lists `+zip`. This specification uses that suffix for the outer container only. Modules do not require individual registrations.

## Identification

| Field | Value |
| --- | --- |
| Type | `application` |
| Subtype | `vnd.brandx+zip` |
| Required parameters | N/A |
| Optional parameters | N/A |
| Encoding | Binary |
| File extension | `.brandx` |
| Magic number | `50 4B 03 04` hexadecimal at offset 0, shared with ZIP |
| Deprecated aliases | N/A |
| Macintosh file type codes | N/A |
| Object identifiers | N/A |
| Intended usage | COMMON |
| Restrictions on usage | N/A |
| Specification | [BRANDX 1.0](../spec/core.md), release 1.0.0 |
| Versioned specification URL | [BRANDX 1.0.0 on GitHub](https://github.com/vikdon/brandx/blob/v1.0.0/spec/core.md) |
| Release | [vikdon/brandx · v1.0.0](https://github.com/vikdon/brandx/releases/tag/v1.0.0) |
| Author and change controller | Viktor Donner |

The ZIP signature alone cannot identify BRANDX. Check the [package relationship](../spec/packaging.md), the manifest's `format` and `formatVersion`, the inventory and the required brand record. The package represents one brand revision whose rules, tokens and assets are linked through that inventory.

## Transport

Transfer the package as binary data. On a mail transport that cannot carry binary data, use a binary-safe transfer encoding such as base64. The format version is inside the package. Do not append a charset or version parameter.

While the name is unregistered, use it only by agreement between endpoints. A generic download can use the following HTTP headers with the original package bytes.

```http
Content-Type: application/octet-stream
Content-Disposition: attachment; filename="studio.brandx"
```

Once a registry entry exists, follow its exact type and parameters.

## Security considerations

BRANDX defines declarative data. It requires no code execution or network retrieval. Treat rules, prompts, template values and adapter settings as untrusted input. Never evaluate them on import. Do not load plug-ins, follow external links or submit assets to remote services automatically. The restricted SVG profile excludes scripts and external resources. Maliciously crafted images, audio, video or fonts can still target decoders. Check declared types, isolate decoders and bound decoded sizes.

Apply the ZIP considerations of [RFC 6839 §3.6](https://www.rfc-editor.org/rfc/rfc6839#section-3.6). The profile excludes encryption, links and ambiguous names. Reject traversal, duplicate or conflicting entries, inconsistent headers and unexpected data. Limit entry counts, compressed and expanded bytes, compression ratios, processing time and memory. Verify actual sizes and CRCs. Never recursively unpack assets.

Apply the JSON and XML guidance in [RFC 8259 §12](https://www.rfc-editor.org/rfc/rfc8259#section-12) and [RFC 7303 §10](https://www.rfc-editor.org/rfc/rfc7303#section-10). Reject duplicate keys, cyclic dependencies, DTDs, external entities and external OPC relationships. Bound nesting and reference processing. Resolve all required references inside the package.

Kits can contain confidential strategies, personal information and licensed recordings. The format provides no authentication, confidentiality or protection against deliberate modification. Use authenticated transport such as TLS, access controls and protected storage. Verify a separate publisher signature when origin assurance is required. ZIP CRCs detect accidental corruption only.

## Interoperability considerations

The package uses a restricted ZIP/OPC layout, a versioned JSON manifest and an independent core brand record. Asset types and DTCG token references must resolve locally. An unavailable required module, including an unavailable dependency, causes a compatibility error. Readers report unsupported optional modules and editors preserve their bytes and descriptors. A generic ZIP extractor cannot check these semantics.

## Applications

The BRANDX reference toolkit creates, reads, validates and re-exports kits. Intended users include brand asset managers, design tools, media production systems and AI-assisted content workflows. MOX.VISION is a planned integration. Exchange does not depend on MOX.VISION.

## Fragment identifiers

Follow the registered `+zip` rules in [RFC 6839 §3.6](https://www.rfc-editor.org/rfc/rfc6839#section-3.6), including any applicable `application/zip` semantics. BRANDX defines no additional URI fragment syntax. The `#` in token and rule references is part of the internal data model.

## Registration reference

The proposal follows the vendor tree described in [RFC 6838 §3.2](https://www.rfc-editor.org/rfc/rfc6838#section-3.2) and the [registration template](https://www.rfc-editor.org/rfc/rfc6838#section-5.6). The release is independent of IANA review. Use the [repository issue tracker](https://github.com/vikdon/brandx/issues) for public technical questions.

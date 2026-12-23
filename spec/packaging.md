# BRANDX 1.0 packaging

A `.brandx` file is one ZIP archive using a restricted profile of
[ECMA-376 Part 2, Open Packaging Conventions, 5th edition](https://ecma-international.org/publications-and-standards/standards/ecma-376/).
The profile selects a single package layout from the options in clauses 6 and 7.
Readers must reject violations of this profile. A generic OPC reader can walk
the parts, while a BRANDX reader must also check [Core](core.md).

## Finding the content

Start with the three required OPC items. All other ZIP items are payloads.

| ZIP item | Role |
| --- | --- |
| `[Content_Types].xml` | OPC media types stream |
| `_rels/.rels` | One relationship from the package to `manifest.json` |
| `_rels/manifest.json.rels` | One relationship from the manifest to each other payload |
| `manifest.json` | Required BRANDX inventory, format version and extension declarations |
| `core.json` | Required brand record |
| `tokens/*.tokens.json`, `extensions/*.json`, `assets/…` | Optional payloads listed by the manifest |

The manifest's `parts` array lists exactly the targets of the manifest
relationships. Each entry must match an existing payload and its OPC media
type. The array excludes the manifest itself and the three OPC items.
The [manifest schema](../schemas/manifest.schema.json) further restricts
the permitted payload paths and types.

### Names

The ZIP name and the manifest path are identical. Prefix the ZIP name with
`/` to obtain the OPC part name. A payload path has at most 240 ASCII bytes.
Each slash-separated segment must match `[A-Za-z0-9][A-Za-z0-9._-]*`
in full and must not end in a dot. The segment before its first dot must
not be `CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9` or `LPT1`–`LPT9`.
The suffix `.rels` is reserved for relationships.

Check reserved names, suffixes, collisions and file/directory conflicts
without regard to ASCII case. Reject repeated names and any payload that
is also a parent directory of another payload. All references must use the
exact spelling of their targets. Never repair, percent-decode, normalize or
interpret a package path as a filesystem path.

## OPC metadata

Use XML 1.0 encoded in UTF-8. Each document may declare only its indicated
namespace. The root has no attributes and contains only the specified
empty child elements, with optional XML whitespace between elements.
Only the attributes shown or explicitly allowed below are valid. They are
unqualified. DTDs, custom entities, comments, CDATA, processing instructions,
markup compatibility extensions and external references are prohibited.

### Media types

`[Content_Types].xml` must include exactly one `Default` for `rels` and
one `Override` per payload. Both required JSON files and extension
documents use `application/json`. Token documents use
`application/design-tokens+json`. Use the asset's declared media type
for each asset. The relationships media type is reserved for OPC.
Parameters are forbidden. This is the complete minimal mapping.

```xml
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels"
           ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Override PartName="/manifest.json" ContentType="application/json"/>
  <Override PartName="/core.json" ContentType="application/json"/>
</Types>
```

### Relationships

Use these two fixed URI identifiers literally. The first example is
`_rels/.rels` for every package.

```xml
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="urn:uuid:9fb433ef-5486-43e3-8451-57d47d6552e4"
                Target="manifest.json"/>
</Relationships>
```

The second is `_rels/manifest.json.rels` for a minimal package. Add a
sibling with the same `Type` for each additional payload.

```xml
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="urn:uuid:80ea8490-d035-49fa-bedc-197223577871"
                Target="core.json"/>
</Relationships>
```

Each `Id` must be unique within its XML file and match
`[A-Za-z_][A-Za-z0-9._-]{0,63}` in full. Readers must accept any child order
and must identify relationships by type and target. `TargetMode` must be
absent or `Internal`. Both sources resolve targets from the package root,
so each `Target` is exactly the relative ZIP path. Duplicate targets,
absolute references, fragments, queries, external links and additional
relationships are prohibited. The URI identifiers require no network access.

## ZIP profile and resource limits

Use classic single-disk ZIP records in the order specified by
[PKWARE APPNOTE §4.3](https://pkware.cachefly.net/webdocs/casestudies/APPNOTE.TXT).
The first local header starts at byte zero with `50 4B 03 04`. This signature
identifies a ZIP candidate. Recognizing BRANDX also requires the OPC
relationships and the BRANDX manifest.

- Use regular files only. Reject directory, volume, symbolic link and special
  file entries. Store each item as one contiguous stream, with method 0
  (stored, extraction version 1.0 or 2.0) or 8 (DEFLATE, version 2.0).
  Only general-purpose flag bit 11 and, for DEFLATE, bits 1 and 2 may be set.
- The central directory must list entries in local-header order. All shared
  header fields, including file names, CRC-32 and lengths, must match exactly.
  Require a complete DEFLATE stream with no trailing bytes when compressed.
  Check the actual uncompressed length and CRC-32 of every item.
- The contiguous local records are followed immediately by the central
  directory and a single end record. No extra fields, comments, data
  descriptors, encryption, ZIP64 records, signatures, gaps, prepended or
  appended data are permitted.

| Limit | Maximum |
| --- | ---: |
| Archive on disk | 260 MiB |
| ZIP entries, including the three OPC items | 1,024 |
| Compressed and uncompressed bytes per entry, each | 64 MiB |
| Uncompressed bytes per OPC metadata item | 1 MiB |
| Total uncompressed bytes, including OPC items | 256 MiB |
| Uncompressed size divided by compressed size per entry | 100 |

One MiB is 1,048,576 bytes. Check the ratio by requiring the uncompressed
size to be at most 100 times the compressed size. A stored empty stream
passes this test. Store a highly compressible item uncompressed if needed.

Check archive bounds, entry counts, lengths and offsets before allocating
buffers. Bound the actual decompressor output even when the declared size
is small. Parse metadata without external entity resolution. Inspect assets
as untrusted data and never execute embedded code. CRC-32 only detects
accidental corruption. It provides no evidence of authorship.

The [reference writer](../tools/packaging_opc.py) uses method 0, fixed ZIP
timestamps and sorted payload paths for reproducibility. Timestamps carry
no brand semantics. An editor may regenerate the OPC metadata while
preserving opaque payloads as required by Core.

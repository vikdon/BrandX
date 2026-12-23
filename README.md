# BRANDX · Open brand kit format

**Stable release 1.0.0 · 23 December 2026 · Viktor Donner**

BRANDX packages a brand's identity, design tokens, assets and usage rules in one `.brandx` file. A design tool can read the palette, a video tool can reuse the same colors in a closing title, and an editor can keep modules it does not understand. The kit works offline and has no dependency on a particular application or AI provider.

[Website](https://brandx.vikdon.com/) · [Editor](https://brandx.vikdon.com/editor/) · [Kits](https://github.com/vikdon/BrandX-kits) · [SDKs](https://github.com/vikdon/BrandX-sdk) · [Read the specification](spec/core.md) · [Open the sample kit](examples/studio.brandx) · [Browse its source](examples/studio/) · [Release history](CHANGELOG.md)

| Property | Value |
| --- | --- |
| File extension | `.brandx` |
| Format version | `1.0` |
| Container | ZIP with a restricted Open Packaging Conventions profile |
| Payloads | UTF-8 JSON, DTCG 2025.10 token documents and local assets |
| Media type | `application/vnd.brandx+zip` · [Registration submitted to IANA](registration/media-type.md) |

## Use BRANDX in an application

Install one SDK to read a kit, resolve design tokens and export an edited copy. Each SDK validates the kit locally.

| Language | Package | Install in your application |
| --- | --- | --- |
| JavaScript · Node.js 22+ | [@vikdon/brandx on npm](https://www.npmjs.com/package/@vikdon/brandx) | `npm install @vikdon/brandx` |
| Python 3.10+ | [vikdon-brandx on PyPI](https://pypi.org/project/vikdon-brandx/) | `python -m pip install vikdon-brandx` |
| PHP 8.2+ · 64-bit | [vikdon/brandx on Packagist](https://packagist.org/packages/vikdon/brandx) | `composer require vikdon/brandx` |

See the [same color lookup in three languages](https://github.com/vikdon/BrandX-sdk#read-the-same-value-three-ways) or [inspect the rules in a campaign kit](https://github.com/vikdon/BrandX-kits#read-a-campaign-kit).

## Try a kit with the reference CLI

Use Python 3.10 or later. Run the commands from the repository root in an environment where `python` selects that interpreter. The tools use one direct dependency, `jsonschema`. Once installed, validation works offline.

```sh
python -m pip install -r requirements.txt
python tools/brandx.py validate examples/studio.brandx
```

The expected result is `OK  BRANDX 1.0  29 payloads`. The fictional Fold Studio kit carries a brand record, a manifest, a logo, a token document and 25 modules. To see how they interact, follow the [AI Video brief](examples/studio/extensions/ai-video.json) to the [logo reveal](examples/studio/extensions/motion.json), its [timing tokens](examples/studio/tokens/brand.tokens.json) and the [audio cue](examples/studio/extensions/audio.json) that shares its trigger.

## Create and edit

Start with a copy of the [minimal source directory](examples/minimal/). Set the brand ID, name, revision, author and modification date in `core.json`. These commands build an unchanged example and open it again.

```sh
python tools/brandx.py pack examples/minimal minimal.brandx
python tools/brandx.py unpack minimal.brandx edit-kit
```

Edit `edit-kit/core.json`, increment the brand revision and update the modification date. Then save and validate the new file.

```sh
python tools/brandx.py pack edit-kit edited.brandx
python tools/brandx.py validate edited.brandx
```

The writer creates the manifest when the source has none. It derives paths, types and module dependencies from the files. All catalog modules are optional by default. To require a capability, use `--require` while generating the manifest.

```sh
python tools/brandx.py pack examples/studio video-kit.brandx --require ai-video
```

Unpacking includes the existing manifest and leaves out the three generated OPC items. If the manifest is present, the writer validates it exactly. Update it when adding or removing parts or changing required flags. Keep the existing manifest when working with third-party modules. Use `repack` to rewrite the container without changing any payload.

```sh
python tools/brandx.py repack examples/studio.brandx copy.brandx
```

Use new output names outside the source directory. The CLI refuses to overwrite an existing destination. Exit code 0 means success, 1 means a file or validation error and 2 means invalid command syntax.

## Implementation guide

| Task | Start here |
| --- | --- |
| Identify a package and read its brand | [Core](spec/core.md), [manifest schema](schemas/manifest.schema.json), [core schema](schemas/core.schema.json) |
| Write ZIP entries and OPC relationships | [Packaging](spec/packaging.md) |
| Share colors, typography, spacing and timing | [DTCG profile](spec/dtcg.md) |
| Choose modules and resolve rules | [Catalog and examples](spec/extensions/README.md), [extension schema](schemas/extensions.schema.json) |
| Integrate motion, audio, video and generative tools | [Media profiles](spec/extensions/media.md) |
| Exchange files over HTTP or email | [Media type and security](registration/media-type.md) |

Include only the modules a kit needs and mark a module required only when ignoring it would change the intended use. Keep shared values in the token document. Include provenance and permissions for every asset. A passing package check covers structure and references. Human approvals, rights clearance, rendered output quality and full media decoding remain separate checks.

## Test an implementation

```sh
python -m unittest discover -s tests -v
```

A conforming full reader accepts [Fold Studio](examples/studio.brandx). A reader without the test-only `future` module must reject [the required-extension fixture](tests/unsupported-required.brandx) with a compatibility error. The [test suite](tests/test_brandx.py) also checks rejection of malformed input and preservation of optional modules across edits.

For an [interoperability report](https://github.com/vikdon/brandx/issues), include the format version, the smallest shareable example, expected behavior and actual result. Remove confidential brand material before posting a public issue.

## Licensing

Copyright © 2026 Viktor Donner. The specification, documentation, examples and sample artwork are available under [CC BY 4.0](LICENSE-DOCS). The reference code, JSON Schemas and tests are available under the [MIT License](LICENSE-CODE). The sample kit is fictional. Anyone distributing another kit must establish rights to its contents separately.

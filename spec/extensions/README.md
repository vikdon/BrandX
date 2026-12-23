# BRANDX extensions

**Version 1.0 · 23 December 2026 · Viktor Donner**

A kit can carry any subset of the modules below that includes all declared dependencies. Each module link opens a Fold Studio example. The sample guide cited in these rules is the fictional brand guide represented by this kit. For example, a print shop can use Color System and Print & Packaging without installing any media modules.

## Inspect a module

From the repository root, use the [Python SDK](https://pypi.org/project/vikdon-brandx/) to inspect the [Brand Compliance example](../../examples/studio/extensions/brand-compliance.json). This example reads rule IDs without executing the checks.

```sh
python -m pip install vikdon-brandx
```

```python
from brandx import Kit

kit = Kit.load("examples/studio.brandx")
for rule in kit.rules("brand-compliance"):
    print(rule["id"], rule["statement"])
```

The [SDK operation table](https://github.com/vikdon/BrandX-sdk#common-operations) lists the equivalent JavaScript and PHP accessors. The contract below defines the format independently of the SDKs.

## Module contract

The [extension schema](../../schemas/extensions.schema.json) selects the profile by `id`. It defines the permitted fields, types, limits and topic vocabulary of every module. The semantic checks below and the [media profiles](media.md) also apply. Each module has its own version. All profiles here accept exactly `"1.0"`. A change in the repository patch version alone does not change this value. Follow the [core compatibility rules](../core.md) for other versions, including optional data preservation.

- The part `extensions/<id>.json` must match its manifest entry in both ID and version. IDs are local to BRANDX and case-sensitive. Use the literal ID `ai-video` for AI Video.
- AI Video depends directly on Audio, Brand Compliance, Generative AI, Motion, Verbal Identity and Video, each at version 1.0. All other profiles have no module dependencies. Asset and token references still require their target parts.
- Every module contains one or more rules. Motion, Audio, Video, Generative AI and AI Video also require structured media data. All remaining modules use the common rule structure with their own allowed topics.
- IDs must be unique within each collection in a module. Authors must preserve IDs across edits to the same concept and assign new IDs to unrelated concepts. A rule reference takes the form `module-id#rule-id` and must resolve within the kit. An unresolved reference or incompatible target makes the referring profile invalid.
- Keep shared values in [DTCG documents](../dtcg.md). Every rule token binding declares its expected type and must resolve to that type. Each token reference occurs at most once per rule. Asset IDs resolve against the core asset list. References convey no authorization to distribute, train on or synthesize from a resource.

## Reading a rule

```json
{
  "id": "captions",
  "topic": "measurement",
  "scope": "Tutorial videos",
  "obligation": "must",
  "source": "Fold Studio sample guide, Brand Compliance",
  "when": "always",
  "statement": "Include captions in the delivered video.",
  "check": {"mode": "measure", "metric": "captions-present", "operator": "eq", "value": true}
}
```

`topic` classifies the rule within its module. `source` cites the authority for the statement. `scope` identifies where the rule applies, while `when` records its condition. The literal `always` applies throughout the scope. Treat any other condition as human-readable text. Resolve applicability through review or trusted application context before checking the result.

| Obligation | Meaning when applicable |
| --- | --- |
| `must` | Require the stated behavior. |
| `must-not` | Enforce the stated prohibition. Write the statement as an explicit negative instruction. |
| `should` | Recommend the behavior and report deviations. |
| `may` | Allow the behavior without requiring it. |

For a `review` check, show `instructions` to a human reviewer. For `measure`, compare a supplied observation to `value` using equality (`eq`), at most (`le`) or at least (`ge`). A true comparison always indicates compliance, including for a prohibition. For example, a prohibited feature would be tested against `false`. A missing measurement, undecided condition or unresolved conflict requires review. A failed mandatory check blocks a claim of compliance. Package validation alone never certifies the produced content.

| Observations | Interpretation |
| --- | --- |
| `width-px`, `height-px`, `duration-ms`, `rate-fps` | Output size in pixels, elapsed milliseconds and nominal frames per second |
| `contrast-ratio` | Ratio `(lighter + 0.05) / (darker + 0.05)` using relative luminances |
| `true-peak-dbtp`, `loudness-lufs` | Maximum true peak in dBTP and programme-integrated loudness in LUFS |
| `captions-present`, `transcript-present` | Boolean presence in the delivery, compared using `eq` |

Use the same measurement procedure and observation scope for each comparison. When those are unclear, request review. Keep prompts, citation strings, conditions and other embedded prose inert during import.

## Brand identity and production

| Module and example | Local ID | Scope of version 1.0 |
| --- | --- | --- |
| [Guidelines](../../examples/studio/extensions/guidelines.json) | `guidelines` | Apply permissions, prohibitions and exceptions in context. |
| [Typography](../../examples/studio/extensions/typography.json) | `typography` | Choose typefaces, establish hierarchy and set text. |
| [Color System](../../examples/studio/extensions/color-system.json) | `color-system` | Assign palette roles, color spaces and allowed pairings. |
| [Layout](../../examples/studio/extensions/layout.json) | `layout` | Set grids, spacing, composition and responsive behavior. |
| [Imagery](../../examples/studio/extensions/imagery.json) | `imagery` | Direct photography and illustration. |
| [Brand Strategy](../../examples/studio/extensions/brand-strategy.json) | `brand-strategy` | Describe positioning, values and audiences. |
| [Verbal Identity](../../examples/studio/extensions/verbal-identity.json) | `verbal-identity` | Control voice, terminology and localized copy. |
| [Motion](../../examples/studio/extensions/motion.json) | `motion` | Specify reusable animation and reduced-motion behavior. |
| [Audio](../../examples/studio/extensions/audio.json) | `audio` | Define sonic cues, voice use and mix targets. |
| [Video](../../examples/studio/extensions/video.json) | `video` | Define delivery profiles, shots, components and effects. |
| [Generative AI](../../examples/studio/extensions/generative-ai.json) | `generative-ai` | Constrain creation, provenance and review across modalities. |
| [Examples](../../examples/studio/extensions/examples.json) | `examples` | Explain suitable and unsuitable applications. |
| [Legal](../../examples/studio/extensions/legal.json) | `legal` | Describe licensing, restrictions and required approvals. |
| [Sources](../../examples/studio/extensions/sources.json) | `sources` | Cite origins and explain how to trace brand decisions. |

## Applications, orchestration and oversight

| Module and example | Local ID | Scope of version 1.0 |
| --- | --- | --- |
| [AI Video](../../examples/studio/extensions/ai-video.json) | `ai-video` | Coordinate reusable generation, direction and acceptance policies. |
| [Digital UI/UX](../../examples/studio/extensions/digital-ui-ux.json) | `digital-ui-ux` | Constrain components, interaction states and themes. |
| [Social Media](../../examples/studio/extensions/social-media.json) | `social-media` | Adapt creative work to publishing channels. |
| [Print & Packaging](../../examples/studio/extensions/print-packaging.json) | `print-packaging` | Control print production, finishes and materials. |
| [3D & Spatial](../../examples/studio/extensions/spatial-3d.json) | `spatial-3d` | Describe 3D assets, materials and immersive uses. |
| [E-commerce](../../examples/studio/extensions/e-commerce.json) | `e-commerce` | Direct product cards, photography and storefronts. |
| [Environmental Branding](../../examples/studio/extensions/environmental-branding.json) | `environmental-branding` | Apply the brand in physical spaces. |
| [AI Agents](../../examples/studio/extensions/ai-agents.json) | `ai-agents` | Define agent behavior, voice and escalation. |
| [Brand Compliance](../../examples/studio/extensions/brand-compliance.json) | `brand-compliance` | State measurable criteria and review requirements. |
| [Accessibility](../../examples/studio/extensions/accessibility.json) | `accessibility` | Define contrast, captions, motion and content alternatives. |
| [Brand Governance](../../examples/studio/extensions/brand-governance.json) | `brand-governance` | Identify decision makers, approvals and exceptions. |

# Media profiles

**Version 1.0 · 23 December 2026 · Viktor Donner**

These profiles record reusable brand direction. An application chooses the actual shots, edit points, renderer and output files. Apply the [common rule model](README.md) and [JSON Schema](../../schemas/extensions.schema.json) before resolving the references below. Names within a collection are case-sensitive. All bounds are inclusive unless stated otherwise.

## Motion

An [animation](../../examples/studio/extensions/motion.json) defines a logo reveal, text animation, entrance, exit or transition. `trigger` names a semantic event supplied by the consuming application. An optional `after` must identify an earlier animation in the array. Wait for the event and any named predecessor to finish, then apply the delay before starting.

- `asset` identifies an image and is required for a logo. `duration` and optional `delay` reference DTCG duration tokens. A missing delay means zero. `easing` references a cubicBezier token. Use the same easing for each interval, with `repeat` giving total plays, including the first.
- Each keyframe gives `at` as a fraction of one play. Values must start at 0, strictly increase and end at 1. Each frame must specify the same nonempty set of animated properties. Interpolate each between adjacent frames. Clamp opacity to the interval from 0 to 1.
- `x` and `y` translate by fractions of frame width and height, positive right and down. Apply uniform `scale` about the subject center, then clockwise `rotationDeg`, then translation. Unspecified transforms leave the original placement unchanged.
- Under a reduced-motion preference, `skip` omits the animation and retains the original subject. `show-start` and `show-end` display the named state immediately. Complete the skipped animation for sequencing purposes.

## Audio

An [audio cue](../../examples/studio/extensions/audio.json) describes an audio logo, music, sound effect or voice. The cue names its trigger in `event` and can cite a core audio asset. Without one it provides direction for a future recording. `character`, `rhythm`, `instruments`, `tempoBpm` and `pronunciation` describe the intended performance.

`mix` sets programme-integrated loudness in LUFS, the maximum true peak in dBTP and ducking as a nonnegative attenuation in dB. `fadeIn` and `fadeOut` reference duration tokens. An audio rule can identify the signal that triggers ducking and the channel to attenuate. Leave such decisions for review if unspecified.

`reference-only` excludes direct reuse of the recording. `playback-after-clearance` requires separate verification of rights. For synthesis, `prohibited` forbids it and `separate-approval` requires explicit authorization. A voice sample grants no permission to clone the voice. Asset restrictions continue to apply.

## Video

A [delivery profile](../../examples/studio/extensions/video.json) describes a square-pixel frame. Derive the aspect ratio from width and height and the frame rate by dividing the FPS numerator by its denominator. Keep dynamic range, color primaries and the caption requirement with the profile. Safe-area insets are fractions of the corresponding frame dimension, measured inward from each edge. Each opposing pair must sum to less than one.

Use rules for framing, camera movement, lighting, focus, captions and overlay placement. `editing` gives a shot length range in frames and a rhythm description. The minimum cannot exceed the maximum. An optional `transition` references a DTCG transition token. `cutOnEvent` names a synchronization event.

### Effects and components

Apply selected effects in their order in the video's `effects` array. The ID is the stable semantic name. The type identifies a shadow, glow, blur, mask, particle treatment, texture, LUT or color grade. `reference` must resolve to a local `video#...` rule with topic `effects`. A linked LUT asset must use the core `.cube` profile with type `application/octet-stream`. Other linked effect assets must be images.

Each parameter has a name unique within its effect, a value, a unit and a range satisfying `min ≤ value ≤ max`. The available units are pixels, degrees, unitless ratios, percentages and exposure stops (`ev`). For example, Fold Studio allows a blur of 3 to 8 pixels on its title shadow and selects 6 pixels. If an effect or parameter cannot be reproduced, `fallback` specifies whether to omit that effect or reject the requested output.

Components are templates for an intro, outro, lower third, title, caption, watermark or call to action. Each slot declares its local ID, kind and whether an output must fill it. Component effect IDs must exist in the video profile. `typography` and `color` refer to DTCG tokens of the corresponding types. An empty component or effect list declares no templates or effects in that category.

## Generative AI

[Prompt records](../../examples/studio/extensions/generative-ai.json) combine a modality with a plain-text template and optional asset references. Use the rules to describe style, required meaning, exclusions, provenance, clearance and human review. Keep instructions independent of any single provider.

A prompt or effect may carry an `adapter` with a name and scalar settings. A consumer may ignore this entire object. It cannot change a rule, grant permission or supply a required dependency. Never execute templates, load plug-ins or submit assets to a service as a side effect of reading a kit.

## AI Video

[AI Video](../../examples/studio/extensions/ai-video.json) ties together six module dependencies through typed references. The example uses a `fold-closes` event to synchronize a paper tap and a logo reveal. It stores both event definitions in the source modules. The orchestration identifies them as `tap` and `reveal`.

| Block | Required interpretation and checks |
| --- | --- |
| `brief` | Read the goal, audience, channel and frame budget. The main profile must occur in `outputs`. The CTA must resolve to a Verbal Identity rule with topic `call-to-action`. |
| `storytelling` | Apply the narrative arc, ordered beats and intended emotion. Exclusions must target Generative AI rules with topic `exclusion`. |
| `scenes` | Treat entries as ordered scene patterns with a subject, frame interval and continuity guidance. Each minimum must fit its maximum. Summed minima must fit the brief. Optional component IDs target Video components. |
| `cinematography` | Resolve each reference to a Video rule about camera, framing, lighting or focus. |
| `visuals` | Resolve the color and typography tokens and the core logo image. Effect IDs target Video effects. An optional `lut` must target an effect of type `lut`. |
| `motion` | Bind a Motion animation to a scene. Each scene and animation pair occurs at most once. |
| `audio` | Bind an Audio cue to a scene at most once. An optional `syncTo` must name an animation bound to that scene whose trigger matches the cue event. |
| `generation` | Resolve the prompt to a Generative AI prompt of modality `video` and policy references to that module's rules. |
| `outputs` | Each target must name a unique Video profile. Its accessibility requirements reference Brand Compliance rules. |
| `compliance` | Resolve Brand Compliance rules for acceptance. Apply each rule's obligation and check mode, including any human review. |

Counts in frames use the main profile's frame rate. When adapting to another rate, preserve the intended duration and check that all constraints remain feasible. A structural check cannot decide whether a generated sequence follows a story arc or whether the underlying footage is cleared for publication.

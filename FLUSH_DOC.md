FLUX.2 TECHNICAL GUIDE (IMAGE REFERENCES REMOVED)

---

## MODEL SCOPE

Two variants:

* FLUX.2 fast — generation and editing, up to 8 outputs.
* FLUX.2 big — same capability, heavier model.

Both support text-to-image, image-to-image, multi-reference editing, structured prompting, and hex-based color control. Negative prompts are not supported.

---

## PROMPTING PRINCIPLES

**Order of importance:** Core subject first, attributes second.
**Specificity:** More detail yields more control.
**Positive constraints only:** Describe what should exist, not what must be excluded.

**Base formulation:**
Subject + Action + Style + Context.

Examples:

* Subject: “ceramic mug”
* Action: “steam rising”
* Style: “ultra-realistic product photography”
* Context: “softbox lighting on concrete surface”

---

## JSON PROMPT FRAMEWORK

Model understands structured JSON for deterministic control. Recommended schema:

```
scene: global setting
subjects: array of objects
    - type (classification)
    - description (attributes)
    - pose (action)
    - position (scene depth: foreground/midground/background)
style: rendering approach
color_palette: exactly three main colors
lighting: lighting description
mood: emotional tone
background: environmental backdrop
composition: rule or layout style
camera:
    angle
    distance
    focus
    lens
    f-number
    ISO
effects: array of post-processing terms
```

JSON is optional but increases predictability.

---

## COLOR CONTROL

Hex codes supported.
For highest fidelity:

* specify the hex
* explicitly mark it as “color” or “hex”
* optionally provide a reference swatch

Model reliably reproduces gradients when specified as start-to-end hex transitions.

---

## TYPOGRAPHY RENDERING

Text requires explicit strings.
Specify:

* exact words
* font style (generic)
* placement
* layout logic

Model does not invent textual content for infographics or UI mocks; all text must be supplied.

---

## INFOGRAPHICS

Model executes layouts but does not generate conceptual content.
You must provide:

* title
* labels
* data values
* chart types
* section order
* color palette
* typography style
* background treatment
* directional flow (left-to-right, top-to-bottom, radial, etc.)

---

## UI / WEB MOCKUPS

Model can render full interfaces from text alone.

Control parameters that matter:

* section order
* exact text strings
* color tokens
* layout structure (“grid”, “sidebar left”, “hero right”)
* element descriptions (“CTA button with text ‘Get started’”)

Provide all text exactly as it should appear.

Camera metadata influences realism but not structure.

---

## STYLE REFERENCES

Model adapts to:

* photorealism
* digicam 2000s
* vintage 80s
* analog film
* selfie-style phone shots
* illustration styles
* sticker formats
* comic panels

Specify style keyword and the rendering characteristics (lighting, grain, lens, composition).

---

## MULTI-LANGUAGE PROMPTING

The language used in the prompt determines the language in the generated text. No translation layer.

---

## IMAGE-TO-IMAGE EDITING

FLUX.2 accepts up to **6 images** as input.

Capabilities:

* cross-photo attribute transfer
* object replacement
* multi-reference blending
* sequential edits
* hex-based color changes using reference images
* collage-based layout (low fidelity fallback)

### Reference Resolution Hierarchy

1. Explicit index (“object from image 2”)
2. Natural-language description (“woman in blue dress”)
3. Scene reasoning
4. Collage inference

### Edit protocol

* Declare what remains unchanged
* Declare specific replacements
* Avoid re-describing the entire scene unless re-interpretation is desired

Example patterns:

* “Replace the top of the person from image 1 with the one from image 2.”
* “This exact image but replace the couple with the people in images 2 and 3.”
* “Change gloves to the color shown in image 2.”

---

## COLLAGE METHOD

One-image collages can emulate multi-reference setups by embedding multiple sub-images in a grid.
Quality drops relative to native multi-reference inputs.

---

## MEME GENERATION

Model can create memes via text-to-image or by editing provided templates.
Specify exact text placement and phrasing.
Model does not infer meme text; everything must be explicit.

---

## COMIC STRIPS

For consistent characters:

* lock physical traits
* lock costume attributes
* lock style and lighting across panels

Panel template:

```
Style:
Character:
Setting:
Text:
Mood:
```

This yields predictable sequential frames.

---

## GENERAL CONTROL RULES

1. No negative prompts.
2. Declare all essential attributes explicitly.
3. Use JSON only when deterministic behavior is required.
4. Use hex references when color accuracy matters.
5. For edits, specify persistence vs change.
6. For UI, specify text exactly.
7. For infographics, specify all data.
8. For cross-image edits, reference by index or description.

---

If you want this converted into a structured multi-section technical spec, a minimal cheat-sheet, or a compressed “operational quick-use” format, specify the target format.

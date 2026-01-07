# Z-Image (Tongyi-MAI) Prompting Guide

**Model Type:** Turbo Diffusion (Flux-like architecture)
**Strengths:** Extreme photorealism, high adherence to prompt, very fast generation.
**Recommended Settings:**
- **Steps:** 9-12 (Do not exceed 15)
- **CFG:** 1.0 (Essential for Turbo models)
- **Sampler:** Euler Ancestral or DPM++ SDE
- **Scheduler:** Beta or DDIM Uniform

## Prompting Strategy

Z-Image thrives on **natural language** combined with specific **high-fidelity keywords**. Unlike SDXL which tolerates "tag soup", Z-Image prefers descriptive sentences but *boosted* by technical tags.

### Key Modifiers (The "Z-Pack")
Append these to ensure photorealism:
> "HDR, UHD, 64K, highly detailed, studio lighting, professional photography, vivid colors, bokeh, high resolution scan"

### Structure
1. **Subject:** "A photo of..."
2. **Details:** Physical features, clothing.
3. **Lighting/Env:** "Soft studio lighting", "Blurred office background".
4. **Z-Pack:** The modifiers listed above.

## Example Prompt

**Subject:** Paul David Smith (Product Manager)

```text
A professional headshot of Paul David Smith, a 38-year-old British Product Manager. He has short brown hair, blue eyes, and a short beard. He is wearing a denim jacket over a navy hoodie. He has a calm, focused expression with a warm genuine smile. Neutral grey background. HDR, UHD, 64K, highly detailed, studio lighting, professional photography, vivid colors, bokeh, high resolution scan.
```

## Troubleshooting

- **Oversaturated?** Check CFG is 1.0. If higher, it burns the image.
- **Blurry?** Ensure resolution is standard (1024x1024).
- **Artifacts?** Reduce step count to 9 or 10.

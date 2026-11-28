---
name: unity-keepsakes-logo-placement
description: Add the small interlocked UK logo to any Unity Keepsakes product print file (apparel, tote bags, wall art, mugs, tumblers, journals, calendars). Use whenever a new design or product needs the brand mark, or when re-doing a product's logo placement. Chooses the gold-and-teal logo on dark items and the navy logo on light items.
---

# Unity Keepsakes logo placement

Use the approved logo file only: `docs/unity-keepsakes/brand/uk-mark-transparent.png`.
Never redraw it. Never use the separate banner-only monogram.

## Rules by product

| Product | Placement | Width (on the print file) | Notes |
|---|---|---|---|
| T-shirt, sweatshirt, long sleeve | Bottom left, just above the hem | 1 inch (about 8.3% of print width) | Keep clear of the text block and the 300 px bottom safe zone is for text only. |
| Tote bag, cloth items | Bottom left, about 1 inch above the bottom seam | 1 inch equivalent | Same logic as apparel. |
| Wall art (poster, canvas, calendar cover) | Bottom center, centered, with "BILINGUAL KEEPSAKES" under it if there's room | about 12% of print width | Keep it inside the frame, not on the photo's key subject. |
| Mug, tumbler | Left side near the base of the wrap, small | about 1 inch on the wrap | Keep away from the handle. |
| Journal or planner cover | Bottom right corner | about 1.2 inch | Matches the women's and men's covers. |

## Color rule

- **Dark item** (navy, black, forest green, maroon, red, deep colors): gold-and-teal logo, as is.
- **Light item** (white, natural, sand, cream, ash, light heathers): the same interlock recolored to navy (14, 30, 64), keeping the alpha channel. The interlock stays the same shape.

## How to run

```
python3 .claude/skills/unity-keepsakes-logo-placement/apply_logo.py \
  --design <print file.png> --out <new file.png> \
  --product tee|tote|wallart|mug|journal \
  --item-color dark|light
```

The script reads the design size, scales the logo to the rule for that product, places it, and writes the new file. Check the result by eye before you use it.

## Process for a whole product line

1. Build the logo versions into `docs/unity-keepsakes/print-files/logo-rollout/`.
2. Commit and push, then use the commit id in the Printful file URLs.
3. Update each variant's file to the light or dark version by its color.
4. Make a mockup and replace the store photo.
5. Preview the product page before calling it done.

## Do not

- Do not put the logo on any text area or inside the 520 px collar zone on apparel.
- Do not use the logo on jokes or humor-only products unless the owner approves.
- Do not skip the color check. Wrong color on a shirt means an unreadable mark.

---
name: travel-photo-collage
description: Turn 5–7 supplied photographs into a travel-memory poster with a large full-width scenic hero, a color-matched bottom field, staggered smaller original photos, and a minimal title. Use for expedition/travel scrapbook collages; does not search private libraries.
---

# Travel Photo Collage

Use the input photographs themselves, not AI-generated restaging. A user can supply files directly without Immich. Preserve faces, weather, scenes and original colors; only EXIF orientation, resizing, and approved cropping are applied. Never modify inputs.

1. Determine destination/title (omit if unknown), choose one strong scenic hero with title-safe upper space, meaningful foreground/depth and an engaging landscape; prefer original horizontal cover photos and avoid huge featureless skies unless intentional, assign 4–6 supporting roles from wide scene, action, portrait, landmark, group, detail/emotional moment. Avoid near-duplicates; let users choose roles if they already specified them.
2. Read `assets/layouts.json`. The design is a square poster with the hero occupying roughly upper 73–76%, the lower section filled with a muted color sampled from the hero's lower region, and asymmetric rectangular photos bridging the boundary. No thick frames, shadows, decorative stickers, text clutter or AI redraw. Select the appropriate 5/6/7 template; reflect or adjust only when needed to protect subjects.
3. Inspect a contact sheet, pick hero first, arrange supporting photos in template order (left to right, tall before lower/stacked when applicable). For each crop adjust centering or reassign slot so important faces/hands/summit signs remain in frame. Use a restrained serif or handwritten-like CJK title; keep readable contrast. Do not invent dates or destination names.
4. Render via `python scripts/compose.py --title "山野日记" --output poster.png hero.jpg photo2.jpg photo3.jpg photo4.jpg photo5.jpg`. Add `--focus focus.json` with array of [x,y] centering values (0..1), one per source. Optional `--color "#627337"`, `--title-color "#FAF9EF"`, `--font /path/to/font.ttc`, `--size 2400`. Use Python 3 and Pillow; optional pillow-heif supports HEIC/HEIF originals. If a format cannot be decoded, use an explicitly labeled high-resolution preview or convert locally without overwriting the original. To view structure without photos, pass `--demo 5|6|7` (schematic only).
5. Review output at full resolution, including title contrast, body/face crops, color coherence, rectangle spacing, no unintended overlaps or out-of-bounds, appropriate aspect ratio. Re-render after changing focus/role or layout. Deliver PNG and, when requested, source layout plus ordered input manifest without private paths. Keep originals unchanged.

If another skill supplies a selected photo manifest, use only confirmed files. Do not automatically search a user's photo collection or publish the output.

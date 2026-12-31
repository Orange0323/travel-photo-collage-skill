# Travel Photo Collage Skill · 旅行记忆拼贴

A portable Agent Skill for turning **5–7 of your own photographs** into a coherent travel-memory poster: one full-width landscape, a complementary lower color field, staggered supporting photographs, and a restrained title.

![Layout preview: 5, 6, and 7 photo layouts](examples/layout-preview.png)

*The preview uses synthetic color blocks as photo placeholders; no real personal photographs are distributed.*

## Features
- Three editable 1:1 templates: one hero photo plus 4, 5, or 6 supporting photos.
- Strong visual hierarchy and original source fidelity: EXIF orientation, crop, resize and compositing only. No generative redraw of faces or landscapes.
- Automatically samples a muted background from the hero; title, color, crop positions and export size are configurable.
- Works with Codex or any Agent Skills-compatible environment; the renderer also works standalone.
- Local processing, no API key, no network required for rendering. This package never connects to photo-library services.

## Use with an agent
Clone this repository into your agent's local skills directory, for example `~/.codex/skills/travel-photo-collage`. Restart/reload the agent's skill discovery if needed. Ask:

> Use the travel-photo-collage skill to arrange these six original photos into a square travel poster. Choose a strong landscape for the large background, preserve each person, and balance the other five photos. Title: “Winter story”.

The agent should inspect the images, choose the hero and supporting roles, determine safe crop centering and render. You may supply your chosen order instead.

## Run directly
Python 3.10+ and Pillow. Install requirements in your own environment:

```sh
python -m pip install -r requirements.txt
# Optional, for HEIC/HEIF originals:
python -m pip install pillow-heif
```

```sh
python scripts/compose.py --title "Winter story" --output poster.jpg hero.jpg a.jpg b.jpg c.jpg d.jpg e.jpg
```

Pass **exactly 5, 6, or 7** files including the hero (first argument). For other themes the same layout works. The script never overwrites existing exports.

Optional settings:
- `--size 2400` for a 2400 × 2400 square (800–6000).
- `--color "#41546A"` to override the sampled lower background.
- `--title-color "#FAF9EF"` for explicit title color.
- `--font /path/to/font.ttf` for a font installed on your system, especially Chinese typography.
- `--focus focus.json`, JSON array of one `[x,y]` crop-centering pair in [0,1] per image; `[0.5,0.5]` is centered.
- `--demo 6` instead of input files to render a schematic with numbered blocks.

The layouts live in [assets/layouts.json](assets/layouts.json) and are normalized canvas rectangles. Modify them while keeping the slots inside the canvas and nonoverlapping. Review the final crop and title contrast before sharing.

## 中文说明
提供 5–7 张同一旅行主题的照片（第一张是主图），自动生成大景观主图、底部取色延伸与错落排列的小图。照片只做等比裁切、缩放与拼接，不重绘、不修人脸、不篡改内容。建议把大景观、人物特写、行动、地标和细节分工，避免重复连拍。

本公开版只有通用拼图能力，不包含私人图库、照片、API 凭据或连接配置。其他图库可独立提供已选定的本地照片，无需改动该 Skill。

## Tests
```sh
python -m unittest discover -s tests -v
```

MIT license. Use only photos you have permission to use; keep private photographs private unless you deliberately choose to share them.

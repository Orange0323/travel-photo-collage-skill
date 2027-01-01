# 旅行记忆拼贴 · Travel Photo Collage Skill

一个可移植的 Agent Skill，用 **5–7 张自己的原始照片** 生成一张旅行记忆海报：选一张大景观作为主图，底部取色延伸，其他照片错落排列，配上简洁地点标题。

## 实际成片 · Gallery

| 广西 · 喀斯特洞穴 | 吉林 · 长白山 |
| :---: | :---: |
| [![广西喀斯特洞穴旅行海报](examples/guangxi-cave.jpg)](examples/guangxi-cave.jpg) | [![长白山旅行海报](examples/changbai-mountain.jpg)](examples/changbai-mountain.jpg) |
| **新疆 · 魔鬼城** | **新疆 · 伊犁草原** |
| [![新疆魔鬼城旅行海报](examples/xinjiang-yardang.jpg)](examples/xinjiang-yardang.jpg) | [![伊犁草原旅行海报](examples/yili-grassland.jpg)](examples/yili-grassland.jpg) |

*实际渲染成片，经摄影者许可公开。仅展示合成后的成片，不分发原始照片。样片仅供视觉参考，不适用软件的 MIT 许可证。以上为已有版式成片。*

<details>
<summary>5 / 6 / 7 张照片版式示意（原版基础模板）</summary>

![5、6、7 张照片的基础版式示意](examples/layout-preview.png)

</details>

## 主要功能

- 随图片数量生成 1:1 布局：一张主图 + 4、5 或 6 张小图。默认在安全范围内随机调整留白、比例、位置和整体镜像，让每张海报有不同的呼吸感。
- 自动从主图底部取出低饱和背景色；标题、背景色、裁切焦点和导出尺寸可配置。
- 照片只进行 EXIF 方向校正、等比裁切、缩放及拼接，不重绘人脸、不改变地点或天气，也不修改原图。
- 支持种子复现、原版固定模板，以及导出不含私人照片路径的版式 JSON。小图保持分隔并在画布内，必要时回退到安全基础模板，不会主动打乱用户指定的输入顺序。
- 支持 Codex 或兼容 Agent Skills 的环境；Python 渲染器可独立执行。拼贴渲染无需 API 密钥和网络；未上传照片时，宿主的已授权只读图库适配器可提供候选清单，通用选择器不会自行连接图库。

## 两种入口：直接复制提示词

请在支持 Skill 安装和代码执行的 AI 工作模式中使用。豆包电脑版请选择「工作任务」及「本地电脑」，普通聊天模式无法安装 Skill；具体宿主能力以实际环境为准。

### ① 已上传照片：直接拼贴

> 请安装并使用这个 Skill：https://github.com/Orange0323/travel-photo-collage-skill 。读取 SKILL.md 和配套脚本，先明确这组照片的核心主题，实际查看后选择最能表达主题的代表性环境大景作主图（不是特写，不能仅凭收藏或审美评分），再按照片数量和构图错落布置不同叙事作用的小图，留出呼吸感，搭配背景色和地点标题。实际运行拼图程序，直接输出可下载的高清海报。只使用上传的原图，不重绘人物或修改人脸。不自动搜索其他图库。如我指定海报人物必须为本人单人照，排除合照和他人主体，只使用我明确确认的本人照片，不凭脸或服装猜测；不确定就让我确认，常规目标为 1–2 张本人照片，没有可信本人照片就先确认或由我明确选择纯景；默认不擅自丢弃我上传的照片。标题用真实已核实地点，避免无意义黑色描边。

### ② 未上传照片：从已授权相册选图并拼贴

> 请安装并使用这个 Skill：https://github.com/Orange0323/travel-photo-collage-skill 。我想制作【地点/旅行主题，例如长白山】的旅行拼贴。若你已有我明确授权的可读相册（如 Immich 或其他图库），仅在获准范围内检索该主题，先明确核心主题并实际查看候选图：主图选最直接表达核心主题的照片，且必须是体现地点和环境叙事的大景，不用局部特写作主图；不能仅凭审美评分或收藏。优先高质量收藏并补齐其他同主题照片，小图用相关不同视角、途中场景、地标、细节及 1–2 张可靠确认的人物图丰富旅行叙事；不选没有叙事意义的随手物件照。如我指定人物必须是本人单人照，排除合照和其他人作为主体，仅选我明确确认或授权相册中已有可信本人标签的素材；未确认的正脸或动作特写不选，不凭脸或服装猜身份。普通风景的背景路人允许但不计人物，没有可信本人图就先给少量合适候选的编号联系表请我确认；包含 1–2 张本人照片是常规成片目标，没有身份确认不能算完成，除非我明确选择纯风景。不重复连拍，标题用真实已核实地点，避免无意义黑色描边。给出选图理由，按需让我确认，再实际拼图并交付高清海报。无授权相册或未连接时请让我上传原图，不自行连接图库。

两种入口共用同一拼贴器。上传 5–7 张默认保留全部；上传数量不合适或选图不足时先协商，不隐式访问图库。图库检索仅由宿主已有的授权只读连接完成，候选清单交给 `scripts/select_photos.py`。[选图清单接口](docs/PHOTO_SELECTOR.md) 包含宿主视觉确认的主题评分、真实叙事价值、收藏、去重、人物及主图筛选规则，不自带图库配置或凭据。真实照片、资产 ID 和清单必须留在获准环境。

也可以将本仓库克隆到 Agent 的本地 Skills 目录，例如 `~/.codex/skills/travel-photo-collage`，必要时重新加载技能。Agent 应先检查原图，选择主图及配角图，调整焦点并渲染；你也可以明确照片顺序。

## 命令行使用

Python 3.10+ 和 Pillow。在自己的环境中安装：

~~~sh
python -m pip install -r requirements.txt
# 可选：支持 HEIC/HEIF 原图
python -m pip install pillow-heif
~~~

~~~sh
python scripts/compose.py --title "山野日记" --output poster.jpg hero.jpg a.jpg b.jpg c.jpg d.jpg e.jpg
~~~

总共传入 **5、6 或 7** 张照片，第一张为主图。脚本不会覆盖已有导出。默认每次生成带有随机变化的版式，终端输出的 seed 可用于复现构图。

可选参数：

- `--seed 123`：以固定种子复现同样照片数量的布局；使用相同输入顺序和其他渲染参数可复现成片。
- `--fixed-layout`：使用原版固定模板，不能与 `--seed` 同时使用。
- `--layout-out layout.json`：另存种子和归一化矩形，不包含照片路径。
- `--size 2400`：输出 2400 × 2400 正方形（范围 800–6000）。
- `--color "#41546A"`：覆盖自动取色背景。
- `--title-color "#FAF9EF"`：指定标题颜色。
- `--font /path/to/font.ttf`：指定本机字体，尤其是中文字形。
- `--focus focus.json`：每张照片对应一组 `[x,y]` 裁切中心，各值在 [0,1]；`[0.5,0.5]` 为居中。
- `--demo 6`：不传照片，渲染编号示意图。

安全基础模板定义在 [assets/layouts.json](assets/layouts.json)。版式生成器执行有界随机调整，并验证留白、边界和小图间距，不满足时回退。正式导出前请检查人脸、人物、重要景物的裁切以及文字对比度。

测试：

~~~sh
python -m unittest discover -s tests -v
~~~

本项目包含通用拼图与清单选图能力，不包含原始私人照片、私人图库、API 凭据或连接配置。图库访问仅由已授权宿主适配器提供。本软件采用 MIT 许可证，仅使用获得许可的照片。

---

# English

A portable Agent Skill for turning **5–7 of your own photographs** into a coherent travel-memory poster: one full-width landscape, a complementary lower color field, staggered supporting photographs, and a restrained title.

See the gallery above for real poster examples from the earlier base layouts, published with the photographer's permission. Only flattened posters are included; the original inputs are not distributed. Gallery photographs are for visual reference and are not covered by the software's MIT license.

## Features

- Count-adaptive square layouts: one hero plus 4, 5, or 6 supporting photos. Bounded randomized spacing, scale, positions, and composition mirroring give each poster some breathing room. Legacy fixed templates remain available.
- Automatically samples a muted background from the hero. Title, color, crop positions, and export size are configurable.
- Preserves original content: EXIF orientation, crop, resize, and compositing only. No generative redraw of faces or landscapes.
- Seed-based reproducibility, fixed layouts, and optional layout JSON export without private photo paths. Separation and bounds are checked; the renderer falls back to a safe base template if needed. Supplied photo order is not shuffled.
- Works with Codex or any Agent Skills-compatible environment; the Python renderer also works standalone. No API key or network required for rendering; an explicitly authorized read-only host adapter may supply album candidates. The generic selector never connects to a library itself.

## Two entry points: copy a prompt

Use an AI work mode that supports skill installation and code execution. Clone this repository into your agent's local skills directory (e.g. `~/.codex/skills/travel-photo-collage`) and restart/reload skill discovery if needed. Ask:

### ① Uploaded photos: compose directly

> Install and use the Skill from https://github.com/Orange0323/travel-photo-collage-skill . Read SKILL.md and the accompanying scripts. Define the core trip theme and visually choose the photo that expresses it best as the cover; choose a representative wide environmental scene rather than a close-up, not favorites or beauty alone. Adapt the supporting layout to the photo count, use complementary colors and a restrained destination title, actually run the renderer, and provide a downloadable high-resolution poster. Use only the original supplied photos; do not redraw people or alter faces, and do not automatically search another album. If I request only solo photos of a specified person, exclude group photos and other person subjects, and use only photos I explicitly confirm; never infer identity from a face or outfit. Ask if uncertain, aim for one or two confirmed subject photos and do not call a scenery-only set final unless I explicitly choose it; do not silently discard my uploaded photos. Use a verified place name and avoid unnecessary black title outlines.

### ② No uploads: select from an authorized album, then compose

> Install and use the Skill at https://github.com/Orange0323/travel-photo-collage-skill . Make a collage about [destination or trip theme]. If you already have my explicitly authorized read-only photo library access (e.g. Immich), search only within the approved scope. Define the core theme and inspect the candidate images. Choose the photo that expresses the core theme best as the cover, from representative wide environmental views rather than details; do not choose it from beauty or favorite status alone. Favor quality favorites and supplement with distinct relevant views, route scenes, landmarks, meaningful details and one or two reliably confirmed person photos when available. Exclude incidental snapshots with no travel-story value; avoid duplicate bursts. If I specify solo photos of a person (e.g. myself), exclude group shots and other subjects; select only photos I confirm or with trusted existing labels in the authorized album. Unconfirmed faces or action close-ups are not candidates; never guess identity from a face or clothing. Incidental background pedestrians are allowed but do not count as the subject. If no confirmed subject photo exists, provide a small numbered contact sheet for me to choose. One or two confirmed subject photos are a required target for a normal specified-person collage; do not call a scenery-only selection final unless I explicitly choose scenery only. Use a verified place name and avoid unnecessary black title outlines. Explain the choices, ask me to confirm if needed, then actually render a high-resolution poster. If an authorized library is not connected, ask for uploads instead; never connect automatically.

Both paths use the same renderer. Keep all 5–7 supplied photos by default and resolve unsuitable counts with the user. The host can normalize authorized read-only search results to a [generic manifest](docs/PHOTO_SELECTOR.md) and call `scripts/select_photos.py`. This package has no credentials or automatic library connector; keep real photos, asset IDs and manifests in the approved environment.

The agent should inspect the images, choose hero and supporting roles, determine safe crop centering, and render. You can supply the chosen order instead.

## Run directly

Python 3.10+ and Pillow. Install requirements in your own environment:

~~~sh
python -m pip install -r requirements.txt
# Optional, for HEIC/HEIF originals:
python -m pip install pillow-heif
~~~

~~~sh
python scripts/compose.py --title "Winter story" --output poster.jpg hero.jpg a.jpg b.jpg c.jpg d.jpg e.jpg
~~~

Pass **exactly 5, 6, or 7** photos including the hero (first argument). The script never overwrites existing exports. The default layout varies by run; the printed seed lets you reproduce the geometry.

Optional settings:

- `--seed 123` reproduces the same geometry for the same photo count; use the same input order and rendering options to reproduce the poster.
- `--fixed-layout` selects the original count-specific template; it cannot be used with `--seed`.
- `--layout-out layout.json` saves seed and normalized rectangles, without private photo paths, to a new file.
- `--size 2400` for a 2400 × 2400 square (800–6000).
- `--color "#41546A"` overrides the sampled lower background.
- `--title-color "#FAF9EF"` specifies title color.
- `--font /path/to/font.ttf` selects a font installed on your system, especially for Chinese typography.
- `--focus focus.json` accepts a JSON array of one `[x,y]` crop-centering pair in [0,1] per photo; `[0.5,0.5]` is centered.
- `--demo 6` instead of input files renders a numbered schematic.

The safe base templates in [assets/layouts.json](assets/layouts.json) hold normalized rectangles. The renderer samples small variations, checks that supporting tiles stay separated and within bounds, and falls back to a base template if necessary. Review the final crop and title contrast before sharing.

Tests:

~~~sh
python -m unittest discover -s tests -v
~~~

MIT license for the software. Use only photos you have permission to use. This public package contains no private source photos, credentials, or photo-library connection settings. An authorized host adapter can supply selected local photos; keep real manifests and album settings private.

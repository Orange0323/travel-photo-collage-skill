---
name: travel-photo-collage
description: Turn 5–7 uploaded photographs or photos selected from an explicitly authorized album manifest into a travel-memory poster with a full-width scenic hero, staggered original photos, and a minimal title. Use for travel photo selection and rendering; never connect to private libraries automatically.
---

# 旅行记忆拼贴

只使用用户上传或明确授权提供的照片原图，不以生成式 AI 重绘场景或人物。保留人物、天气、场景及原色，仅允许 EXIF 方向校正、缩放及合理裁切。绝不修改原文件。

**选图验收规则：** 主图必须是真实表达旅行地点及核心主题的环境大景，不是细节或人物特写。宿主实际目视后用 `environmental_view=true` 标注已核实大景。小图以丰富叙事的具体小景、路途、地标、人物和有意义细节为主。指定主体人物（如用户本人）时，常规成片须包含 1–2 张由用户明确确认或授权图库中可信既有标签确认的本人照片；没有确认素材则提供最少一组编号候选联系表，请用户选择，返回 `needs_confirmation`，不要把纯景草稿当最终交付。仅用户明确选择纯景时设置 `landscape_only=true`，背景路人不计人物；不凭脸、衣着或推测识别。如果用户明确只要指定人物的单人照，设置 single_subject_only=true；人物素材还须经确认是该人的单人照（subject_is_single=true），排除合照及其他人物主体。背景路人不影响单人主体。上传照片默认保留，冲突时请用户确认而非静默删除。题字无不必要黑描边。


## 入口路由

- 有上传：5–7 张默认全部保留，直接拼贴；数量不足/过多时确认，不自动访问相册。尊重指定主图和顺序。若用户明确要求只展示某个人（如本人），只采用用户指定/确认素材；无法确认的上传照片先协商，不擅自丢弃。
- 无上传：仅在用户明确授权可读相册且宿主已有 Immich 或其他图库适配器时，使用其只读能力按主题、地点、事件、日期（若明确）检索。先确定具体核心主题，实际查看照片或缩略图，记录主题表达强度（theme_score）与叙事价值（story_relevant）。主图限定在能体现地点与环境的代表性大景，优先最直接表达主题者，不用特写代替，也不能仅凭视觉质量或收藏；缺主题评分只可作暂定推荐，实际视觉确认后再渲染。优先高质量收藏，同时补齐其他同主题照片；小图采用相关不同视角、途中场景、地标和有意义的细节，排除无关、无叙事价值的随手物件、近重复及连拍。人物 1–2 张需用户或已授权图库中可信的既有标签确认；若用户指定人物（如本人），清单标记 subject_mode=specified，仅使用有指定主体确认（subject_confirmed=true）的照片。未确认的他人正脸、动作特写不选，不能凭脸部或服装猜是谁。普通风景中自然路人背景可保留、不能计作人物主体。没有可信指定人物就先向用户提供编号候选联系表，不将纯景草稿视为成品；用户明确选择纯景除外。无授权、无连接或范围不明确则请用户上传或明确主题，不自行配置图库。
- 宿主整理已授权候选为[清单接口](docs/PHOTO_SELECTOR.md)，运行 `python scripts/select_photos.py --manifest candidates.json --output selected.json`。检查选择理由、实际缩略图和身份确认，必要时请用户确认。仅 ready 后在获准环境获取选中原图，按序交给同一拼贴器。非 ready 不扩大范围，不凑数。真实照片、清单、资产 ID、配置不得提交公共仓库。

## 生成海报

1. 先明确核心主题，再确定目的地及标题（未知则省略）；实际浏览联系表，优先选择一张最能直接表达主题的、具有层次、完整环境大景、标题安全空间的主图，优先使用横向照片；除非有意为之，避免大片无内容天空。其余 4–6 张照片分配不同角色：远景、行动、人物、地标、合照、细节或情绪瞬间。避免同质连拍。已有用户指定顺序时尊重它。
2. 读取 `assets/layouts.json`。构图为正方形，主图占上方约 73–76%，底部从主图下区域取低饱和背景色，小图跨越上下区域并错落排列。无粗边框、阴影、贴纸、冗杂文字。根据 5/6/7 张输入选择基础拓扑；渲染器默认在边界及间距约束下随机调整小图留白、比例、位置和整体镜像。保留呼吸感，避免随意重叠，不任意打乱用户确认的照片顺序。
3. 主图作为输入第一张，小图按基础模板角色排列；随机版式可能整体镜像，可通过导出的布局确认最终槽位。按需调整裁切中心或重分配槽位，保留重要的人脸、手、路标、山峰。标题使用克制的衬线或手写风格中文字体，确保清晰可读；核实地点、地标及日期，不清楚则采用真实区域名或省略；标题简洁有对比度，避免无意义黑色描边。
4. 执行：`python scripts/compose.py --title "山野日记" --output poster.png hero.jpg photo2.jpg photo3.jpg photo4.jpg photo5.jpg`。用 `--focus focus.json` 提供各图的 [x,y] 裁切中心(0..1)，`--seed 123` 固定随机版式，`--fixed-layout` 恢复原固定模板（不能与 seed 同用），`--layout-out layout.json` 保存种子及归一化几何。可选 `--color "#627337"`、`--title-color "#FAF9EF"`、`--font /path/to/font.ttc`、`--size 2400`。Python 3.10+ / Pillow；可选 pillow-heif 支持 HEIC/HEIF。若格式无法解码，使用明确说明的高清预览或本地转换，不能覆盖原图。使用 `--demo 5|6|7` 可生成不含照片的版式示意。
5. 检查全分辨率成片，包括人脸及身体裁切、地点标题及对比度、配色与节奏、边界与小图间距。如需修改小图裁切或角色，用相同 seed 复现几何；如需换一种布局，换 seed。交付高清 PNG 或 JPEG，需要时附不含私人路径的版式和输入顺序清单。保持原始照片不变。

高返工的新设计或批量交付遵循 [交付与局部修订规范](docs/delivery-workflow.md)：先小样与关键设计取舍、确认后锁定版本；局部换图仅影响指定槽位，校验原片和非影响区域。已有明确确认的常规任务不重复审批。

其他 Skill 可提供已确认的选图清单；只读取明确授权的照片，不自动连接私人图库或公开成片。

---

# Travel Photo Collage

Use original uploaded or explicitly authorized photographs, not AI-generated restaging. Preserve faces, weather, scenes and original colors; only EXIF orientation, resizing, and approved cropping are applied. Never modify inputs.

## Entry-point routing

- Uploads present: keep all 5–7 supplied photos by default and compose directly. Confirm unsuitable counts and respect user-selected hero and order; never access another album automatically. If the user explicitly restricts the poster to a specified person, use only confirmed subject photos and resolve uncertain uploads with the user; do not silently discard their selected files.
- No uploads: only use an actually available read-only host adapter for an explicitly authorized album (Immich or another library). Search within approved topic/place/event/date scope. Define the specific core theme first and actually inspect the photos or thumbnails. Record direct theme expression (theme_score) and narrative relevance (story_relevant). The cover must be a representative wide environmental view expressing the core trip theme, not a detail or person close-up. Host visual assessment can mark environmental_view=true; rank theme expression within suitable scenic views, not aesthetics or favorite status alone. Missing theme scores indicate a provisional choice requiring visual confirmation. Prefer quality favorites and enrich the trip story with distinct related views, route scenes, landmarks, purposeful details and one or two diverse reliably confirmed subject photos when the user specifies a person. Exclude incidental object snapshots without story value. When a user specifies a person (e.g. themselves), use subject_mode=specified and retain photos with subject_confirmed=true based only on explicit user confirmation or trusted existing labels in the authorized library. Never infer identity from appearance or clothes; exclude unconfirmed faces or action close-ups as subjects. Ordinary background pedestrians in scenic views are allowed but do not count as subject photos. If no verified target photo exists, provide a small numbered candidate contact sheet and ask the user to choose. A normal specified-subject collage needs one or two confirmed subject photos; do not call a provisional scenery-only set final unless the user explicitly chooses scenery only (landscape_only=true). Ask for uploads when access or authorization is unavailable, and clarify an unknown topic/scope rather than inventing configuration.
- Normalize authorized candidates to the [manifest interface](docs/PHOTO_SELECTOR.md), run `python scripts/select_photos.py --manifest candidates.json --output selected.json`, visually review thumbnail choices, reasons, identity and duplicates, and ask the user to confirm when necessary. Only ready results proceed: materialize selected authorized original photos and feed them in order to the same renderer. Never broaden scope on a non-ready result. Keep real photos, manifests, asset IDs and gallery settings outside the public repository.

## Render

1. Define the core trip theme, determine destination/title (omit if unknown), visually choose one wide environmental hero that expresses the theme most directly with title-safe upper space, meaningful foreground/depth and an engaging landscape; prefer original horizontal cover photos and avoid huge featureless skies unless intentional, assign 4–6 supporting roles from wide scene, action, portrait, landmark, group, detail/emotional moment. Avoid near-duplicates; let users choose roles if they already specified them.
2. Read `assets/layouts.json`. The design is a square poster with the hero occupying roughly upper 73–76%, the lower section filled with a muted color sampled from the hero's lower region, and asymmetric rectangular photos bridging the boundary. No thick frames, shadows, decorative stickers, text clutter or AI redraw. Choose the 5/6/7 base topology; the renderer generates a bounded random variation by default. Preserve breathing room, review the crop, and use a chosen seed for revisions. Avoid arbitrary image overlap or shuffling a user-confirmed order.
3. Inspect a contact sheet, pick hero first, arrange supporting photos in base-template order (the randomized layout may mirror the whole composition; use the saved layout to inspect final slot order). For each crop adjust centering or reassign slot so important faces/hands/summit signs remain in frame. Use a restrained serif or handwritten-like CJK title; keep readable contrast. Use verified dates, place names or regional labels when exact landmarks are unclear. Keep the title legible and avoid needless black outlines.
4. Render via `python scripts/compose.py --title "山野日记" --output poster.png hero.jpg photo2.jpg photo3.jpg photo4.jpg photo5.jpg`. Add `--focus focus.json` with array of [x,y] centering values (0..1), one per source. Use `--seed 123` for reproducible revisions, or `--fixed-layout` for the original template; save seed and normalized geometry with `--layout-out layout.json`. Optional `--color "#627337"`, `--title-color "#FAF9EF"`, `--font /path/to/font.ttc`, `--size 2400`. Use Python 3.10+ and Pillow; optional pillow-heif supports HEIC/HEIF originals. If a format cannot be decoded, use an explicitly labeled high-resolution preview or convert locally without overwriting the original. To view structure without photos, pass `--demo 5|6|7` (schematic only).
5. Review output at full resolution, including title contrast, body/face crops, color coherence, rectangle spacing, no unintended overlaps or out-of-bounds, appropriate aspect ratio. Re-render with the same seed after changing focus/role, or a different seed to try a new layout. Deliver PNG or JPEG and, when requested, source layout plus ordered input manifest without private paths. Keep originals unchanged.

If another skill supplies a selected photo manifest, use only confirmed files. Do not automatically connect to a private gallery or publish the output.

**Acceptance guard:** For specified-subject collages, require 1–2 explicitly confirmed subject photos alongside a wide environmental hero. If missing, show the user numbered candidate photos and treat scenery-only output as provisional; only an explicit user scenery-only choice permits `landscape_only=true`. Background pedestrians do not count. If the user specifies solo photos only, set single_subject_only=true and require subject_is_single=true based on visual composition plus trusted subject attestation; exclude groups and other subjects. Preserve user-uploaded sets, asking about conflicts instead of silently discarding them.

For new or costly batch designs, follow the [delivery and revision workflow](docs/delivery-workflow.md): preview significant choices, lock the confirmed configuration, and preserve unaffected slots and source files during localized revisions. Do not ask for repetitive approval of routine confirmed steps.

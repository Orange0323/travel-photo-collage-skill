# 选图适配器及清单接口

通用选图程序接受上传照片或已有授权图库的候选信息，输出 5–7 图拼贴的候选顺序和理由。它不是 Immich 服务端、爬虫、人脸识别模型或权限管理器，不联网、不读取图片字节。

**选图验收：** 主图必须是具有地点/主题代表性的环境大景，局部细节不得代替。指定本人或其他明确主体时，常规成片须包含 1–2 张用户明确确认或授权图库可信既有标签确认的主体照片；无可靠确认则返回 needs_confirmation，给编号联系表请用户选。用户明确选择纯风景才允许 landscape_only=true。如果用户指定仅该人物单人照，设置 single_subject_only=true，并确认 subject_is_single=true，排除合照及其他人主体，普通背景路人不受影响。

## 宿主职责

1. 有上传优先直接拼贴；5–7 张默认全部保留。无上传时，仅在用户明确授权相册且宿主有相应只读适配器后，按指定主题/地点/事件/日期范围检索。Immich 的收藏、语义搜索和元数据均可作为线索；其他图库也可实现相同接口。未连接、授权不明或主题缺失时问用户，不猜测配置、不索要无必要信息。
2. 宿主先确定具体核心主题，再实际查看缩略图，确认主题相关性、主题表达强度、真实叙事价值、画质、重复组及人物证据。主图限定在代表性环境大景内比较主题表达强度，局部特写不作主图，而不是凭收藏或泛审美评分；小图用不同相关视角、路途、地标、有意义的细节、人物丰富真实旅行叙事。收藏是偏好，不压过主题匹配和多样性。无叙事价值的随手物件不入相册选择结果。未知人物主体不得入选相册候选；明确非主体的远处路人可保留、不计人物配额。如果用户明确要求指定人物（例如本人），设 subject_mode=specified，只能以用户明确指定或已授权相册内可信既有标签确认 subject_confirmed=true。未确认他人的正脸、动作特写不选，不凭人脸或衣着猜身份。无可靠本人图则先给编号候选联系表请用户确认，1–2 张本人为常规成片目标，未确认不是最终交付；明确纯景除外。普通上传仍尊重用户选择，若指定主体与上传照片冲突则请确认而不是静默删除。质量为宿主统一评估（0–1），不是脚本的自动审美评分。
3. 只读生成本地清单并运行选择器。检查实际照片、构图、选择理由和人物确认；不够时不擅自扩范围、替换素材或凑数。必要时请用户确认。仅把选中的授权原图获取到获准环境，再交给同一渲染器，第一张为主图。
4. 原图、真实候选清单、资产 ID、图库配置和人物信息仅留获准环境，不加入公共仓库，不修改原图、收藏或相册内容。

## JSON v1

| 根字段 | 要求 |
| --- | --- |
| `schema_version` | 固定 1 |
| `source` | `uploads` 或 `album` |
| `subject_mode` | 可选：默认 `general`；用户指定人物时 `specified`，人物主体必须有 `subject_confirmed=true` 的可靠授权证据。 |
| `landscape_only` | 可选布尔值，仅当用户明确选择纯风景时为 true；指定主体无可靠素材默认不得视为最终成片。 |
| `single_subject_only` | 可选布尔值；用户指定单人照时为 true，必须 subject_mode=specified，不能纳入合照或未确认单人主体。 |
| `authorization` | 相册必填：`{"granted":true,"scope":"获准范围"}`。仅表示宿主已确认授权，不是权限凭证或赋权操作。 |
| `topic` | 相册必填，已指定主题/地点/事件，或附日期范围 |
| `count` | 可选 5/6/7，相册默认尝试 6、允许 5 |
| `min_quality` | 可选，图库质量下限默认 0.45，宿主需采用统一评分；不能为凑数盲目降阈值 |
| `photos` | 候选数组 |

| 每项字段 | 含义 |
| --- | --- |
| `asset_id` | 唯一不透明本地引用，真实值私有 |
| `role` | `hero` / `landscape` / `landmark` / `portrait` / `activity` / `action` / `group` / `detail` / `other` |
| `width`, `height` | 正整数，优先 EXIF 旋转后的显示尺寸 |
| `quality` | 0–1 宿主评估 |
| `theme_match` | 相册仅 true 入选，宿主核实该地点/旅行事件或主题范围，不确定不能猜测 |
| `theme_score` | 可选，0–1，由宿主实际查看照片后评估对具体核心主题的直接表达；优先于收藏和泛审美决定主图。缺失不臆造，主图需视觉复核。 |
| `environmental_view` | 宿主实际目视确认代表性环境大景为 true；特写/细节为 false，缺失需视觉复核。 |
| `story_relevant` | 可选布尔值，由宿主评估是否真正贡献旅行叙事。false 从相册候选排除；上传照片仅提醒、不擅自替换。缺失不假定，需复核。 |
| `favorite` | 可选收藏标记，默认 false |
| `contains_person`, `person_confirmed` | 相册必填，是否有人及用户或可信证据是否确认目标人物 |
| `person_is_subject` | 可选。含人时默认 true，明确自然背景路人可 false，不计人物配额 |
| `subject_confirmed` | 可选布尔：只在用户明确确认是指定人物或获准图库有可信既有主体标签时 true；同时要求 `contains_person` 和 `person_confirmed` 为 true，且为人物主体。不做身份识别；specified 模式缺失不能代替本人。 |
| `subject_is_single` | 可选布尔值；仅在用户确认或可信授权标签确认指定主体且实际查看确认是单人主体时 true；合照不能为 true，普通背景路人不计。 |
| `authorized` | 可选，false 排除；宿主只应提供获准范围内候选 |
| `duplicate_group`, `burst_group`, `content_sha256` | 可选去重标记，同组不重复选 |
| `story_group` | 可选场景/故事组，鼓励多样性 |
| `captured_at`, `path` | 可由宿主本地维护；脚本不读取图片、不将这些字段写入输出 |

仅示意一条虚构候选，正式清单须具备足量 5–7 图：

~~~json
{
  "schema_version": 1,
  "source": "album",
  "authorization": {"granted": true, "scope": "synthetic demonstration only"},
  "topic": "fictional mountain outing",
  "count": 5,
  "photos": [
    {
      "asset_id": "synthetic-candidate-001",
      "role": "landscape",
      "width": 1600,
      "height": 900,
      "quality": 0.9,
      "theme_match": true,
      "theme_score": 0.92,
      "story_relevant": true,
      "favorite": true,
      "contains_person": false,
      "person_confirmed": false,
      "story_group": "fictional-scene-A"
    }
  ]
}
~~~

~~~sh
python scripts/select_photos.py --manifest candidates.json --output selected.json
~~~

状态为 `ready`、`needs_confirmation` 或 `insufficient_candidates`。仅 ready 才进入拼贴且仍需视觉验收，非 ready 退出码 2；输出文件不可覆盖。选择顺序、角色、收藏标记、可靠人物/指定主体确认标记、理由和警告会写入新文件，不包含原路径、图库配置或人物身份。主图先限定于代表性环境大景，再按已评估的核心主题表达排序（缺评分为暂定，不能假称识图判断）；目标人物 1–2 张且不同角色或场景；指定主体模式只使用确认的目标本人，无确认时必须返回 needs_confirmation 并请用户编号选图，明确纯景除外，再依据收藏、画质和多样性补足。小图考虑不同真实叙事内容，已知无叙事价值的物件照不入选；选择对固定清单确定性复现，版式变化由拼贴器 seed 控制。选图程序无法独立识别人脸、语义质量及重复视觉内容，必须依赖宿主提供的有效证据。

---

# Photo selector adapter and manifest

This generic metadata selector has no network access, gallery credentials, photo reader, facial recognition model or authorization service.

- Uploaded photos have priority. Keep the confirmed 5–7-photo set by default; ask before changing unsuitable counts or fetching replacements.
- Without uploads, search only through an actually available read-only host adapter for the user's explicitly authorized album, within the requested theme/place/event/date scope. Immich or another library may provide favorites, metadata and semantic candidates. If the topic, scope or connector is missing, ask for the necessary clarification or uploads; never invent album configuration.
- The host defines a specific core theme, visually inspects thumbnails and records theme_score (direct visual expression of the theme, 0–1), story_relevant (whether the photo contributes to the actual trip narrative), quality, duplicate groups and person evidence. Highest assessed theme expression within suitable representative wide environmental views wins the cover; environmental_view=true records actual visual review, false excludes detail framing from hero selection; missing scores cannot establish visual meaning and require review. Exclude album photos explicitly marked as incidental with no story value, but never silently discard uploads. Favor quality favorites and supplement with varied related views, route scenes, landmarks, purposeful details and one or two diverse confirmed person photos when available. When a user specifies a person (e.g. themselves), set subject_mode=specified and accept person subjects only when subject_confirmed=true based on explicit user confirmation or a trusted existing label in an authorized library. Never guess identity from faces or clothing, or include unconfirmed other-person portraits/action close-ups. Incidental background pedestrians are allowed but do not count toward subject slots. Without a confirmed specified target, provide a small numbered contact sheet for the user to confirm. Status is needs_confirmation until at least one and ideally two confirmed subject photos are selected, or the user explicitly chooses scenery-only (landscape_only=true). Do not present provisional scenery as final. For an explicitly solo-only request set single_subject_only=true and require subject_is_single=true: a confirmed specified person photographed as the sole intentional subject. Group photos and other person subjects are excluded; background pedestrians remain allowed. Preserve ordinary uploads; when a specified-subject upload conflict exists, ask rather than silently dropping files.
- Use the schema v1 table and synthetic JSON example above. `authorization.granted` records existing host-confirmed approval; it cannot grant permission. The selector cannot independently prove identity, deduplicate pixels or discover photos.
- Run `python scripts/select_photos.py --manifest candidates.json --output selected.json`. Only a ready result proceeds after visual review and any needed user confirmation. Non-ready exits 2; never broaden the search scope or fabricate inputs.
- Materialize only authorized selected originals in the approved environment. Pass them in order to `compose.py` (hero first). Use verified place/region titles and avoid unnecessary black title outlines. Keep actual manifests, asset IDs, original photos and library settings outside this public repository. Never overwrite original files or change the library. Selection is deterministic; layout randomness is controlled by the renderer seed.

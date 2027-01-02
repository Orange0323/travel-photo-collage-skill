# 旅行拼贴交付与局部修订 / Travel collage delivery and revision

## 中文

本规范补充 SKILL.md，统一质量流程而不规定每次作品的具体审美。适用于用户上传或明确授权的照片；不自动访问图库、不上传原片或真实清单、不推断人物身份。

1. **候选**：先明确地点、核心主题和照片角色。编号联系表显示主景候选、叙事多样性、人物确认、授权和裁切风险。默认保留用户上传的照片；有冲突时先协商。主景必须表达旅行主题，不仅追求美观。
2. **小样**：新的画风、主题、构图或大批量任务先输出低分辨率小样及最多几项高返工的取舍（选项、理由、备选）。已明确的素材及模板可直接执行，不逐图重复审批；有需要确认的身份或关键分歧才暂停对应部分。
3. **锁定**：确认素材编号和顺序、主图槽位、标题、seed、布局几何、裁切中心、尺寸和渲染版本。仅在获准环境保存真实素材映射；公开记录仅使用合成示例和非私人配置。
4. **高清**：按锁定配置渲染，核验尺寸、主体裁切、地点、文字、间距、隐私元数据和原片 SHA-256。将技术验收与审美确认分开；未经授权不公开成片。
5. **局部修订**：用户说换某张小图时，保留未指定槽位、标题、背景和 seed/几何不变。若换主图会影响配色或全局构图，先说明影响范围。只重新渲染必要成片；其他文件字节保持不变。PNG 可比较非影响区域像素，JPEG 重编码时说明容差，不称逐像素相同。保留旧版供回滚。

设计选择只记录高价值的关键取舍：选择／理由／备选／证据／状态／作用范围。单次审美确认不自动变成未来默认值。

### 最小回归验收（合成素材）

- 以 5、6、7 张编号色块验证输入数量、固定 seed 与布局可复现。
- 确认主图与小图顺序、比例、裁切边界；未证实的人物身份不计入已确认主体。
- 同一配置局部替换后检查原图哈希不变、非影响槽位及区域保持一致；必要时检查区域而非只看最终文件哈希。
- 不足数量、授权冲突或未确认人物按现行 Skill 返回待确认/降级，不凑数。
- 导出不带未经授权的隐私元数据。合成测试不代表实际照片审美通过。

## English

This workflow supplements SKILL.md without prescribing a single artistic style. Use only uploaded or explicitly authorized originals. Never infer a person's identity, access another album automatically, or publish private inputs.

1. **Candidates:** identify the destination, story and visual roles. Use a numbered contact sheet for high-impact choices; keep supplied photos unless the user agrees to a change. Prioritize a theme-relevant environmental hero.
2. **Preview:** use an inexpensive low-resolution preview before costly new styles or batch work. Explain only consequential choices, alternatives and reasons. Do not seek repeated approval for already confirmed material or routine work.
3. **Lock:** preserve the confirmed photo order, hero, title, seed, layout geometry, crop centers, dimensions and renderer version. Keep private asset mappings local.
4. **Export:** render the locked version and separately check technical accuracy, visual acceptance, metadata and source integrity.
5. **Revise locally:** change only the requested slot. Preserve other slots, title, background and geometry. A new hero can alter global color and layout, so disclose that tradeoff. Do not redo unrelated outputs. Compare unaffected pixels using lossless intermediate output, or document JPEG re-encoding tolerances. Keep the previous version for rollback.

Record consequential design choices, rationale, alternatives, evidence, status and scope. Approval of one result is not a standing style preference. Regression-test 5/6/7 synthetic images, deterministic seeds, unconfirmed subject rejection, authorized inputs, local replacement and original-file integrity. Synthetic tests establish engineering behavior, not aesthetic approval.

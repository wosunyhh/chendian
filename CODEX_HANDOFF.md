# CODEX_HANDOFF

## 项目定位

本项目用于沉淀日常工作中收集到的游戏视觉参考图，并把它们转化为可复用的设计规律、生成提示词和资产方向。当前重点是休闲合并/经营类游戏的活动图、道具图标、背包/仓库货架 UI。

用户偏好的总体方向：

- 女性向、休闲合并、经营装修类手游美术。
- 软 3D / 3D-lite，圆润但不能过分 Q 弹。
- 干净高明度配色，避免脏、暗、厚重、科技感过强。
- 道具和 UI 要有生活化隐喻，不能只是普通面板。

## 已完成工作

### 1. 视觉参考库初步整理

参考路径：

`C:\Users\EDY\Documents\New project\image_reference\by_game`

已统计该库包含约 3698 张图片，主要游戏目录：

- `Gossip Harbor`
- `A_SeasideEscape`
- `Coin Master`
- `Matchington Mansion`
- `Tasty Travels`
- `Aqua Match`
- `A-foodstars`
- `WorldTourMerge`
- `麦吉的庄园`

已输出总结文件：

- `design_reference_summary.md`

主要沉淀：

- 休闲合并游戏 UI 常用高饱和但干净的软 3D 风格。
- 商城/礼包图常用大圆角弹窗、强奖励曝光、绿色购买按钮。
- 活动图常见进度条、节点奖励、宝箱终点、周任务/节日皮肤包装。
- 图标需要圆润、厚边、强高光、材质清晰，小尺寸可读。

### 2. 图标候选生成

已生成金币、体力、钻石三类九宫格候选图：

- `icon_candidates/coin_icon_candidates.png`
- `icon_candidates/energy_icon_candidates.png`
- `icon_candidates/diamond_icon_candidates.png`

可后续继续做：

- 按用户选择的九宫格位置拆单图。
- 转透明 PNG。
- 统一导出 256、512、1024 尺寸。

### 3. 背包/仓库货架 UI 探索

已围绕“仓库/背包/货架”做多轮方案探索，目录：

- `inventory_ui_concepts/`

重要设计规则已记录在：

- `inventory_storage_design_notes.md`

过程中的关键方向：

- 初始参考图是一个竖版手游仓库货架弹窗。
- 用户认为好的点：冷色柜体、横向层板、存放空间、物品陈列和收纳感。
- 用户明确要求：框体必须服务“仓库/背包”的隐喻，不能只是板子。
- 内部隔板是可滑动内容区，外框像固定遮罩窗口。
- 单屏应展示多层货架，底部半层可作为继续滑动提示。
- 每层一排 4 个物品/槽位。
- 底部没有储物功能，不要做过多无用装饰。
- 顶部是标题区，需要设计但不能繁复。

后续又有一次关键调整：

- 用户最初要求左右两侧轻微外鼓、不要死板。
- 后来明确改为：左右两边不要向外扩，没有弧度。
- 最新方向应以“左右直立平行侧柱”为准。

最新较重要文件：

- `inventory_clean_style_straight_sides_01.png`

这版特点：

- 左右侧柱直立平行。
- 保留拱形顶部和开放货架。
- 框体更轻、更干净。
- 仍需继续校准艺术风格，用户反馈此前版本“又圆润又厚重，颜色还脏”。

### 4. 艺术风格分析

用户提供了一组泳池、栈桥、烘焙店等场景小组件参考图，用于总结后续复刻风格。

已总结出的风格关键词：

- 欧美休闲手游 3D-lite。
- 拟物但不写实，卡通但不幼稚。
- 轮廓圆润，但不是笨重。
- 高明度、干净、柔和的颜色。
- 柔光棚拍感，底部接地阴影。
- 材质以软塑料、玻璃、轻木纹、厚叶片植物为主。
- 细节“够用但不碎”，避免脏纹理和过度装饰。

适用于后续提示词的核心句：

```text
casual merge game asset, soft 3D cartoon style, rounded but refined shapes, clean bright colors, smooth plastic or acrylic material, soft bevels, gentle highlights, subtle contact shadow, polished mobile game prop, female-oriented casual game, no harsh metal reflection, no dirty texture, no grunge
```

## 关键设计决策

### 仓库/货架 UI 当前正确方向

以后继续生成或精修时，优先遵守：

- 结构以用户给的货架参考图为基准。
- 拱形顶部。
- 竖长方形开放货架。
- 左右侧柱直立，不外扩，无弧度。
- 横向隔板清楚。
- 整体不能太厚、太圆、太笨重。
- 颜色不能脏，不能暗。
- 青绿色/薄荷绿外框可以保留，但要更干净、更清透。
- 内部隔板可用低饱和蓝灰/雾蓝。
- 避免霓虹、科技感、强金属、深蓝柜体、脏绿、门把手、封闭冰箱门。

### 图 1 / 图 2 参考使用规则

用户曾多次强调：

- 某张活动图只可作为艺术风格和配色参考，不要出现其内容。
- 不要带入 Bingo、仓鼠、宝箱、棋盘、进度条、角色、说明栏等内容。
- 若参考图是结构图，则只取结构。
- 若参考图是风格图，则只取渲染语言、颜色、质感。

## 重要文件

### 文档

- `design_reference_summary.md`  
  视觉参考库初步总结。

- `inventory_storage_design_notes.md`  
  背包/仓库货架 UI 设计规则记录。

- `CODEX_HANDOFF.md`  
  当前交接文件。

### 观察板

- `contact_sheet_activity_paid.jpg`
- `contact_sheet_kv_popup_icon.jpg`

### 图标候选

- `icon_candidates/coin_icon_candidates.png`
- `icon_candidates/energy_icon_candidates.png`
- `icon_candidates/diamond_icon_candidates.png`

### 仓库 UI 方案目录

- `inventory_ui_concepts/`

其中较新的关键文件：

- `inventory_clean_style_rework_01.png`
- `inventory_clean_style_rework_02.png`
- `inventory_clean_style_straight_sides_01.png`
- `inventory_reference_structure_soft3d_01.png`
- `inventory_reference_structure_soft3d_02.png`
- `inventory_reference_structure_soft3d_03.png`
- `inventory_shelf_image2_style_from_image1_01.png`

### 其他生成资产

工作区里还有礼盒、心形贴纸、亚克力置物架等后续探索资产：

- `gift-box-heart-rotation-variants/`
- `gift-box-rotation-variants/`
- `gift-box-question-mark-game-icon.png`
- `heart-sticker-*.png`
- `acrylic_shelf_bg_*.png`
- `frame_with_4_acrylic_tray_rows.png`

## 运行方式 / 工作流

当前项目主要是视觉分析和图片生成，没有传统代码运行入口。

常用工作流：

1. 用户给图片、链接或本地文件夹。
2. 先分析风格、结构、配色、交互隐喻。
3. 把结论沉淀到 Markdown。
4. 使用 `imagegen` 生成图标或 UI 方案。
5. 将生成图从默认生成目录复制到项目目录。
6. 用户反馈后继续收紧提示词和视觉规则。

图片生成默认位置：

`C:\Users\EDY\.codex\generated_images\019f2770-527e-7131-bba1-41e6358c2b8d`

项目内常用保存位置：

- 图标：`icon_candidates/`
- 仓库 UI：`inventory_ui_concepts/`

## 未完成待办

- 继续把仓库/货架 UI 的艺术风格拉回参考图组的轻盈干净风格。
- 避免再次生成厚重、圆鼓、脏色版本。
- 基于 `inventory_clean_style_straight_sides_01.png` 或用户最新参考图继续做精修。
- 需要生成时优先做单张精修，而不是大量发散方案，除非用户明确要多方案。
- 金币、体力、钻石图标还未拆单图和透明化。
- 视觉参考库还可以继续按节日、活动类型、图标、弹窗、商城付费做更细分类。

## 后续生成仓库 UI 的建议 Prompt 方向

```text
以给定货架结构为基准，绘制竖版 9:16 手游仓库/背包开放货架 UI。保留拱形顶部、直立左右侧柱、横向开放隔板、简单底座。艺术风格为女性向休闲合并游戏轻量软 3D，框体轻薄、倒角克制、颜色干净明亮。外框为清透薄荷青绿，内部隔板为低饱和雾蓝灰，柔和高光和细腻接地阴影。不要厚重圆鼓，不要脏绿色，不要科技感，不要霓虹，不要深蓝柜体，不要金属强反光，不要门和把手，不要添加参考图中的具体内容。
```


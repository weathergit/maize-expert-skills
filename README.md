# 玉米种植专家 Skills（王克如 / 李少昆团队）

把两位玉米密植高产精准调控专家的知识与田间决策流程，整理成**大模型可直接加载和调用**的 Agent Skills 技能包。每个技能包含 `SKILL.md`（触发元数据 + 工作原则 + 路由 + 输出格式 + 安全边界）、按需加载的 `references/`、输出用 `assets/`，以及 OpenAI Codex 界面配置 `agents/openai.yaml`；仓库根目录另提供机器可读目录 `skills.json` 与 function-calling 工具定义 `tool-schema.json`。

| 技能 ID | 专家 | 定位 |
|---|---|---|
| `corn-planting-expert` | 王克如 | 基于田间实操与讲座视频字幕蒸馏，按地区、品种、目标产量、生育期和田间条件做系统诊断、全年方案与复盘 |
| `li-shaokun-maize` | 李少昆团队 | 看苗定农事，面向农户口语问答、当下决策、株距核算、分次水肥与整季看图干活 |

> 本仓库只包含结构化蒸馏后的技能文件，不包含原始田间视频与字幕；农艺结论与证据等级见各技能内的 `references/source-notes.md` 与 `references/evidence.md`。

## 目录结构

```text
.
├── README.md                          # 本说明
├── skills.json                        # 机器可读技能目录：元数据、触发词、资源索引、输出契约、安全边界
├── tool-schema.json                   # OpenAI function-calling 工具定义（list / load skill / load resource）
├── scripts/
│   └── validate_skills.py             # 校验 YAML 元数据、JSON 清单、引用路径与文件完整性
├── corn-planting-expert/              # 王克如
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   └── references/
│       ├── decision-framework.md      # 产量拆解、密度决策、目标产量反推、十项归纳、现场诊断
│       ├── regions-and-varieties.md   # 东北、通辽、黄淮海、新疆、沙地、黑土与选种
│       ├── growth-stage-calendar.md   # 叶龄识别与播前至收获的阶段窗口
│       ├── management-operations.md   # 整地、播种、密度、水肥、化控、植保、无人机、叶面肥
│       ├── diagnostics-and-safety.md  # 早衰、空秆、倒伏、药害、畸形穗、分蘖、缺锌、旱涝与农药安全
│       └── source-notes.md            # 素材范围、证据等级与转写问题说明
└── li-shaokun-maize/                  # 李少昆团队
    ├── SKILL.md
    ├── agents/openai.yaml
    ├── references/
    │   ├── field.md                   # 籽粒玉米田间操作表、株距换算、水肥分配
    │   └── evidence.md                # 技术依据、公开链接与适用范围
    └── assets/
        ├── field.png                  # 看苗干活图
        └── field.pdf                  # A4 打印页
```

## 安装

### WorkBuddy

- **项目级**：把 `corn-planting-expert/` 和 `li-shaokun-maize/` 复制到工作区 `.workbuddy/skills/`。
- **全局**：复制到 `~/.workbuddy/skills/`，所有项目可用。

### Claude Code / 兼容 Agent Skills 的宿主

将上面两个技能目录放入项目的 `.claude/skills/`（或宿主规定的 skills 目录）。宿主按 SKILL.md 的 `name` + `description` 自动触发，并按文档内链接渐进式读取 `references/`。

### OpenAI Codex

每个技能自带 `agents/openai.yaml`，提供 `display_name`、`short_description` 与 `default_prompt`；将技能目录放入 Codex 的 skills 目录即可。

### 通用大模型（Function Calling / 自建 Agent）

1. 把 `tool-schema.json` 中的 `tools` 注册给模型。
2. 宿主读取本仓库 `skills.json` 实现三个工具：
   - `list_expert_skills`：返回技能列表（来自 `skills.json`）。
   - `load_expert_skill(skill_id)`：返回 `<skill_id>/SKILL.md` 全文。
   - `load_expert_resource(skill_id, resource_path)`：返回对应 `references/` 文件内容，或 `assets/` 文件给最终输出。
3. 按 `tool-schema.json` 的 `invocation_protocol` 执行：先选技能 → 加载 SKILL.md → 按路由按需加载资源 → 按 `output_contract` 与 `safety_boundaries` 作答。
4. 不使用工具调用的平台，也可直接把对应 `SKILL.md` 作为系统提示词注入，再按其中链接提供参考资料。

## 调用示例

```json
{
  "tool": "load_expert_skill",
  "arguments": { "skill_id": "corn-planting-expert" }
}
```

```json
{
  "tool": "load_expert_resource",
  "arguments": {
    "skill_id": "corn-planting-expert",
    "resource_path": "references/decision-framework.md"
  }
}
```

```json
{
  "tool": "load_expert_resource",
  "arguments": {
    "skill_id": "li-shaokun-maize",
    "resource_path": "references/field.md"
  }
}
```

**典型问法**：

- 王克如：「通辽春玉米，迪卡159，目标产量 1100 kg/亩，密度和分次追肥怎么定？」「大喇叭口药害后畸形穗怎么判断？」
- 李少昆团队：「玉米刚吐丝，昨天刚下雨，还要不要浇？」「行距 0.60 米、每亩保苗 5000 株，株距多少厘米？」

## 技能选择建议

- 需要**系统方案、区域与品种适配、产量反推、异常诊断与证据追溯** → `corn-planting-expert`。
- 需要**农户口语化当下决策、株距核算、看图干活、整季农事排程** → `li-shaokun-maize`。
- 两个技能对同一问题的口径需要对照时，可同时加载，并在回答中明确区分「王克如素材结论」与「李少昆团队技术/地方建议/算例」。

## 安全边界

两个技能均明确要求：**先识别约束，再给方案**；不得把示范田的亩株数、肥量、药量或高产纪录直接复制到其他地块。农药、化控剂、叶面肥和混配建议必须服从当地登记、产品标签、抗性治理、安全间隔期和天气限制；不确定时要求咨询当地植保或农技人员。本技能不替代品种审定公告、土壤检测或当地农技部门意见。

## 校验

```bash
python scripts/validate_skills.py
```

脚本检查：两个 `SKILL.md` 的 YAML frontmatter 必填字段、命名规范、元数据完整性、`skills.json` 与 `tool-schema.json` 的 JSON 合法性、所有 `entrypoints` / `resources` 路径是否存在。

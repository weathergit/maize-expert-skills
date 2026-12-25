# 玉米种植专家 Skills（王克如 / 李少昆团队）

## 项目介绍

本项目把王克如与李少昆团队的玉米种植决策能力，整理成大模型可直接加载使用的标准技能包。每个技能由 `SKILL.md`（触发描述、工作原则、路由规则、输出格式）和按需加载的 `references/`、`assets/` 组成，并附带 `skills.json` 机器可读目录与 `tool-schema.json` 工具调用定义，适配 WorkBuddy、豆包等主流智能体平台及自建 Agent。

| 技能 ID | 专家 | 适用场景 |
|---|---|---|
| `wang-keru-maize` | 王克如 | 按地区、品种、目标产量、生育期和田间条件做玉米种植规划、全年方案、问题诊断与复盘 |
| `li-shaokun-maize` | 李少昆团队 | 农户口语问答、当下该干什么、株距核算、分次水肥、看苗干活与整季农事安排 |

```text
.
├── README.md                          # 项目介绍与使用方式
├── skills.json                        # 机器可读技能目录（触发词、入口、资源索引、安全边界）
├── tool-schema.json                   # Function Calling 工具定义与调用流程
├── scripts/validate_skills.py         # 技能包完整性校验脚本
├── wang-keru-maize/                   # 王克如技能
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   └── references/                    # 决策框架、地区品种、生育期日历、管理操作、诊断与安全、素材说明
└── li-shaokun-maize/                  # 李少昆团队技能
    ├── SKILL.md
    ├── agents/openai.yaml
    ├── references/                    # 田间操作表、技术依据与适用范围
    └── assets/                        # 看苗干活图（PNG）、A4 打印页（PDF）
```

## 使用方式

### 1. WorkBuddy

- **项目级**：将 `wang-keru-maize/`、`li-shaokun-maize/` 复制到工作区 `.workbuddy/skills/`。
- **全局**：复制到 `~/.workbuddy/skills/`，所有项目可用。
- 安装后直接提问即可，例如「通辽春玉米密度和分次追肥怎么定」「玉米刚吐丝，昨天刚下雨，还要不要浇？」；也可在对话中用 `/wang-keru-maize` 或 `/li-shaokun-maize` 指定技能。

### 2. 豆包（智能体 / 扣子工作流）

**豆包智能体（提示词 + 知识库）**

1. 在豆包创建智能体，进入「人设与回复逻辑」，粘贴 `wang-keru-maize/SKILL.md` 或 `li-shaokun-maize/SKILL.md` 的正文（去掉开头的 `---` YAML 元数据块）。
2. 把对应 `references/*.md` 上传到智能体知识库，并在提示词中保留「按路由读取参考资料」的要求，让模型按需检索而不是一次塞满上下文。
3. 需要输出整季看图干活图或 A4 打印页时，把 `li-shaokun-maize/assets/field.png`、`field.pdf` 也加入知识库或作为回答附件。
4. 若希望一个智能体同时支持两位专家，把两个 `SKILL.md` 正文都放入提示词，并说明「按问题匹配专家，回答时标明观点来自哪位专家」；也可参考 `skills.json` 的 `router` 字段写路由规则。

**豆包 API / 扣子（Coze）工作流**

- 将 `tool-schema.json` 中的 `list_expert_skills`、`load_expert_skill`、`load_expert_resource` 注册为函数或插件，宿主按 `skills.json` 返回对应 `SKILL.md` 与 `references/` 内容。
- 简化方案：直接用 `SKILL.md` 作为 system prompt，把 `references/*.md` 作为知识库检索源。

### 3. Claude Code / OpenAI Codex

- **Claude Code**：将两个技能目录放入 `.claude/skills/`，按 `name` + `description` 自动触发。
- **Codex**：每个技能自带 `agents/openai.yaml`（`display_name`、`short_description`、`default_prompt`），放入 Codex 的 skills 目录即可。

### 4. 其他大模型与自建 Agent（Function Calling）

1. 注册 `tool-schema.json` 中的三个工具：`list_expert_skills`、`load_expert_skill(skill_id)`、`load_expert_resource(skill_id, resource_path)`。
2. 宿主读取 `skills.json` 实现工具：按 `description` 与 `trigger_keywords` 选择技能，返回对应 `SKILL.md` 内容，再按路由返回所需 `references/` 或 `assets/` 文件。
3. 调用示例：

```json
{ "tool": "load_expert_skill", "arguments": { "skill_id": "wang-keru-maize" } }
```

```json
{ "tool": "load_expert_resource", "arguments": { "skill_id": "wang-keru-maize", "resource_path": "references/decision-framework.md" } }
```

```json
{ "tool": "load_expert_resource", "arguments": { "skill_id": "li-shaokun-maize", "resource_path": "references/field.md" } }
```

### 5. 技能选择与自检

- 系统方案、区域与品种适配、产量反推、复杂诊断 → `wang-keru-maize`
- 农户口语化当下决策、株距核算、看图干活、整季农事排程 → `li-shaokun-maize`

```bash
python scripts/validate_skills.py
```

该脚本检查 `SKILL.md` 元数据、`skills.json` 与 `tool-schema.json` 合法性，以及所有引用路径是否存在。

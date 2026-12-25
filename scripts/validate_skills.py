#!/usr/bin/env python3
"""校验玉米种植专家技能包的元数据、清单、引用路径与文件完整性（仅使用标准库）。"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "skills.json"
TOOL_SCHEMA = ROOT / "tool-schema.json"


def parse_frontmatter(text: str) -> dict:
    if not text.startswith("---"):
        raise ValueError("缺少 YAML frontmatter")
    match = re.match(r"^---\n(.*?)\n---\n?", text, re.DOTALL)
    if not match:
        raise ValueError("YAML frontmatter 格式不合法")
    fields = {}
    for line in match.group(1).splitlines():
        m = re.match(r"^([a-zA-Z_][a-zA-Z0-9_]*):\s*(.*)$", line)
        if m:
            fields[m.group(1)] = m.group(2).strip().strip('"').strip("'")
    return fields


def main() -> int:
    errors = []
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    tool_schema = json.loads(TOOL_SCHEMA.read_text(encoding="utf-8"))
    skills = catalog.get("skills", [])
    if len(skills) != 2:
        errors.append(f"skills.json 应包含 2 个技能，实际 {len(skills)} 个")

    ids = [s["id"] for s in skills]
    for skill in skills:
        sid = skill["id"]
        skill_dir = ROOT / sid
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"[{sid}] 缺少 SKILL.md")
            continue
        text = skill_md.read_text(encoding="utf-8")
        try:
            fm = parse_frontmatter(text)
        except ValueError as exc:
            errors.append(f"[{sid}] {exc}")
            continue
        for key in ("name", "description", "agent_created", "metadata"):
            if key not in fm:
                errors.append(f"[{sid}] frontmatter 缺少 {key}")
        if fm.get("name") != sid:
            errors.append(f"[{sid}] frontmatter name={fm.get('name')!r} 与目录名不一致")
        if not re.match(r"^[a-z0-9-]+$", fm.get("name", "")):
            errors.append(f"[{sid}] name 不符合 hyphen-case 规范")
        if "<" in fm.get("description", "") or ">" in fm.get("description", ""):
            errors.append(f"[{sid}] description 含尖括号")
        if fm.get("agent_created") != "true":
            errors.append(f"[{sid}] agent_created 应为 true")
        for meta_key in ("expert", "version", "domain", "source_type"):
            if f"{meta_key}:" not in text.split("---")[1]:
                errors.append(f"[{sid}] metadata 缺少 {meta_key}")

        entrypoints = skill.get("entrypoints", {})
        for rel in list(entrypoints.values()) + [r["path"] for r in skill.get("resources", [])]:
            if not (ROOT / rel).is_file():
                errors.append(f"[{sid}] 清单中的文件不存在: {rel}")

        # 校验 SKILL.md 正文中的相对文件链接
        for link in re.findall(r"\]\(([^)]+)\)", text.split("---", 2)[2]):
            if link.startswith(("http://", "https://", "#")):
                continue
            target = (skill_dir / link).resolve()
            if not target.is_file():
                errors.append(f"[{sid}] SKILL.md 链接目标不存在: {link}")

        print(f"OK  {sid}  ({len(skill.get('resources', []))} 个资源)")

    funcs = [t["function"]["name"] for t in tool_schema.get("tools", [])]
    expected = {"list_expert_skills", "load_expert_skill", "load_expert_resource"}
    if expected - set(funcs):
        errors.append(f"tool-schema.json 缺少工具: {sorted(expected - set(funcs))}")
    load_skill = next((t for t in tool_schema["tools"] if t["function"]["name"] == "load_expert_skill"), None)
    if load_skill:
        enum = load_skill["function"]["parameters"]["properties"]["skill_id"].get("enum", [])
        if set(enum) != set(ids):
            errors.append("tool-schema.json 的 skill_id enum 与 skills.json 不一致")

    if errors:
        print("\n校验失败：")
        for e in errors:
            print(" -", e)
        return 1
    print("\n全部通过：元数据、机器可读清单、工具 Schema 与引用路径均有效。")
    return 0


if __name__ == "__main__":
    sys.exit(main())

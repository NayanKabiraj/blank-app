"""Validate the documentary skills: frontmatter, required sections, minimum substance, integration links, the 86-name contract.

    python3 documentary-studio/automation/scripts/validate_skills.py [--json]
Exit code 1 on any failure.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from skills_data import ORCHESTRATOR, SKILLS  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
SK = ROOT / ".claude" / "skills"
REQUIRED = ["## When to use", "## Role and responsibilities", "## Workflow", "## Inputs", "## Expected outputs", "## Quality standards",
            "## Error handling", "## Repository integration", "## Integration with other skills", "## Template"]


def check_skill(name: str) -> list[str]:
    p = SK / name / "SKILL.md"
    if not p.exists():
        return ["missing SKILL.md"]
    t = p.read_text(encoding="utf-8")
    out = []
    m = re.match(r"^---\nname: (.+)\ndescription: (.+)\n---\n", t)
    if not m:
        return ["bad frontmatter (needs name and description)"]
    if m.group(1).strip() != name:
        out.append(f"frontmatter name {m.group(1)!r} != folder {name!r}")
    if len(m.group(2)) < 60:
        out.append("description too short")
    out += [f"missing section {s}" for s in REQUIRED if s not in t]
    if len(t.split()) < 220:
        out.append(f"only {len(t.split())} words (placeholder?)")
    if len(re.findall(r"^\d+\. ", t, re.M)) < 4:
        out.append("workflow has fewer than 4 numbered steps")
    for ref in re.findall(r"`([a-z0-9-]+)`", t.split("## Integration with other skills")[-1].split("## Template")[0]):
        if ref not in SKILLS and ref != ORCHESTRATOR and ref != "documentary-quality-controller":
            out.append(f"integration link to unknown skill {ref}")
    return out


def main() -> int:
    report = {}
    for n in list(SKILLS) + [ORCHESTRATOR]:
        report[n] = check_skill(n)
    # the orchestrator must mention every specialist skill
    orch = (SK / ORCHESTRATOR / "SKILL.md").read_text(encoding="utf-8") if (SK / ORCHESTRATOR / "SKILL.md").exists() else ""
    missing = [n for n in SKILLS if n not in orch]
    bad = {k: v for k, v in report.items() if v}
    if "--json" in sys.argv:
        print(json.dumps({"skills": len(report), "failures": bad, "not_in_orchestrator": missing}, indent=1))
    else:
        print(f"{len(SKILLS)} specialist skills + orchestrator checked")
        for k, v in bad.items():
            print("FAIL", k, v)
        if missing:
            print("orchestrator does not mention:", missing)
        if not bad and not missing and len(SKILLS) == 86:
            print("ALL SKILLS VALID")
    return 1 if (bad or missing or len(SKILLS) != 86) else 0


if __name__ == "__main__":
    raise SystemExit(main())

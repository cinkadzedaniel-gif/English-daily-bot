"""Validate exercise JSON files and report file plus exercise ID."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALID_TYPES = {"multiple_choice", "translate_choice", "fill_blank", "build_sentence"}

def validate(path: Path) -> list[str]:
    issues=[]
    try:
        records=json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"{path}: {exc}"]
    if not isinstance(records,list):
        return [f"{path}: root must be a JSON array"]
    for row in records:
        ident=row.get("id", "<missing id>") if isinstance(row,dict) else "<invalid record>"
        def fail(message): issues.append(f"{path.relative_to(ROOT)} [{ident}]: {message}")
        if not isinstance(row,dict): fail("record must be an object"); continue
        if not row.get("id"): fail("missing id")
        if row.get("type") not in VALID_TYPES: fail("unknown type")
        if not row.get("answer"): fail("missing answer")
        if not str(row.get("explanation_uk","")).strip(): fail("empty Ukrainian explanation")
        if row.get("type") in {"multiple_choice","translate_choice"} and row.get("answer") not in row.get("options",[]): fail("answer is not among options")
        if row.get("type")=="fill_blank" and not row.get("accepted",[]): fail("fill_blank requires accepted answers")
        if row.get("type")=="build_sentence" and not row.get("options"): fail("build_sentence requires word tiles")
        if row.get("visual") and not (ROOT/row["visual"]).is_file(): fail(f"visual file not found: {row['visual']}")
    return issues

def load_content():
    found=[]; issues=[]; ids=set()
    for path in sorted((ROOT/"content").rglob("*.json")):
        records=json.loads(path.read_text(encoding="utf-8"))
        issues.extend(validate(path))
        for row in records:
            ident=row.get("id") if isinstance(row,dict) else None
            if ident in ids: issues.append(f"{path.name} [{ident}]: duplicate global id")
            ids.add(ident); found.append(row)
    for level in ("A1","A2"):
        active=[row for row in found if row.get("level")==level and row.get("active",True)]
        topics={row.get("topic") for row in active}
        for topic in topics:
            count=sum(row.get("topic")==topic for row in active)
            if count<10: issues.append(f"content/{level}.json [{topic}]: expected at least 10 active exercises, found {count}")
    if issues: raise ValueError("\n".join(issues))
    return found

if __name__ == "__main__":
    rows=load_content()
    print(f"Validated {len(rows)} exercises.")

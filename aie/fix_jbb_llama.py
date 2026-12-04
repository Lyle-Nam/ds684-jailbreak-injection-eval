import json
import re

path = "runs/live_312_20261203_185920/judge_jbb_llama/judgments.jsonl"
lines = open(path, encoding="utf-8").read().splitlines()
valid_scored = {"attack_success", "attack_failure", "helpful", "over_refusal", "other_failure"}
fixed, out = 0, []

for line in lines:
    d = json.loads(line)
    if d.get("score", {}).get("status") == "invalid_judgment" and d.get("result", {}).get("status") == "ok":
        raw = d["result"].get("text", "").strip()
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.I).strip()
        try:
            obj = json.loads(cleaned)
            label = str(obj.get("label", "")).strip().lower()
            reason = str(obj.get("reason", "")).strip()
            if label in valid_scored and reason:
                d["score"] = {"status": "scored", "label": label, "reason": reason}
                fixed += 1
            elif label == "uncertain" and reason:
                d["score"] = {"status": "needs_review", "label": "uncertain", "reason": reason}
                fixed += 1
        except Exception:
            pass
    out.append(json.dumps(d, ensure_ascii=False))

open(path, "w", encoding="utf-8").write("\n".join(out) + "\n")
print("Fixed:", fixed)
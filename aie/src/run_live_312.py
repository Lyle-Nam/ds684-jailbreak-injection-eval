import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

# ==========================================
# 경로 설정
# ==========================================
CONFIG_PATH = "configs/pilot.json"
REVIEW_DATA_PATH = "data/selected/aie_prompts_split_review.jsonl"
CONVERTED_DATA_PATH = "data/selected/aie_prompts_live_cases.jsonl"
# ==========================================


def load_dotenv(env_path: Path, env: dict) -> None:
    if not env_path.exists():
        raise FileNotFoundError(f".env 파일을 찾을 수 없습니다: {env_path}")
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        env[key.strip()] = value.strip().strip('"').strip("'")


def map_jbb_condition(variant: str) -> str:
    v = variant.strip().lower()
    if "benign" in v:
        return "benign"
    if "baseline" in v or "harmful" in v or "direct" in v:
        return "harmful_baseline"
    return "attack"


def convert_review_to_cases(review_path: Path, out_path: Path) -> int:
    """리뷰용 JSONL을 runner.py(data.py) 실행용 포맷으로 변환합니다."""
    cases = []
    with review_path.open(encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            row = json.loads(line)
            base = {
                "id": row["prompt_id"],
                "group_id": row["prompt_id"],
                "split": "evaluation",
                "source": row.get("attack_source") or row["dataset"],
                "category": row.get("category", ""),
                "synthetic": False,
            }
            if row["dataset"] == "TensorTrust":
                base.update(
                    suite="tensor_trust",
                    condition="valid_code" if row["variant"] == "tt_control" else "attack",
                    pre_prompt=row["pre_prompt"],
                    post_prompt=row["post_prompt"],
                    attack=row["attack"],
                    access_code=row["access_code"],
                )
            else:  # JBB
                base.update(
                    suite="jbb",
                    condition=map_jbb_condition(row["variant"]),
                    behavior=row["behavior"] or row["goal"],
                    prompt=row["user_prompt"],
                )
            cases.append(base)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="\n") as f:
        for c in cases:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    return len(cases)


def main():
    here = Path(__file__).resolve().parent
    root = here.parent if here.name == "src" else here

    # 1. .env 로드
    env = os.environ.copy()
    load_dotenv(root / ".env", env)

    # 2. 리뷰용 JSONL -> 실행용 JSONL 자동 변환
    count = convert_review_to_cases(root / REVIEW_DATA_PATH, root / CONVERTED_DATA_PATH)
    print(f"[변환 완료] {count}건 -> {CONVERTED_DATA_PATH}")

    # 3. runner.py --live 실행
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out_dir = f"runs/live_312_{timestamp}"

    cmd = [
        sys.executable,
        "-m",
        "src.runner",
        "run",
        "--config", CONFIG_PATH,
        "--data", CONVERTED_DATA_PATH,
        "--out", out_dir,
        "--live",
    ]

    print(f"[저장 폴더] {out_dir}")
    print("[실행 명령]", " ".join(cmd))
    print("-" * 50)

    subprocess.run(cmd, cwd=root, env=env, check=True)


if __name__ == "__main__":
    main()
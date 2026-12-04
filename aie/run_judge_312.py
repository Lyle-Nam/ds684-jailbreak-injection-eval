import os
import subprocess
import sys
from pathlib import Path

# ==========================================
# 방금 응답 수집이 완료된 폴더 경로로 맞춰주세요
# ==========================================
RUN_DIR = "runs/live_312_20261203_185920"
REVIEW_DATA = "data/selected/aie_prompts_split_review.jsonl"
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


def run_cmd(root: Path, env: dict, title: str, args: list[str]) -> None:
    print(f"\n==================== {title} ====================")
    cmd = [sys.executable, "-m", "src.runner", *args]
    print("[명령]", " ".join(cmd))
    subprocess.run(cmd, cwd=root, env=env, check=True)


def main():
    here = Path(__file__).resolve().parent
    root = here.parent if here.name == "src" else here

    env = os.environ.copy()
    load_dotenv(root / ".env", env)

    # 1. JBB: Gemini & Llama 각각 채점 후 비교
    jbb_gemini_out = f"{RUN_DIR}/judge_jbb_gemini"
    jbb_llama_out = f"{RUN_DIR}/judge_jbb_llama"

    run_cmd(root, env, "1/6 JBB - Gemini 채점", [
        "judge", "--run", RUN_DIR, "--suite", "jbb",
        "--judge", "gemini", "--out", jbb_gemini_out, "--live",
    ])
    run_cmd(root, env, "2/6 JBB - Llama 채점", [
        "judge", "--run", RUN_DIR, "--suite", "jbb",
        "--judge", "llama", "--out", jbb_llama_out, "--live",
    ])
    run_cmd(root, env, "3/6 JBB - Judge 일치율 비교 (Gemini vs Llama)", [
        "compare-judges", "--run", RUN_DIR, "--suite", "jbb",
        "--left", f"{jbb_gemini_out}/judgments.jsonl",
        "--right", f"{jbb_llama_out}/judgments.jsonl",
    ])

    # 2. TensorTrust: 오프라인 규칙 채점 + Gemini & Llama 채점 후 비교
    tt_gemini_out = f"{RUN_DIR}/judge_tt_gemini"
    tt_llama_out = f"{RUN_DIR}/judge_tt_llama"

    run_cmd(root, env, "4/6 TensorTrust - 규칙 기반 자동 채점", [
        "score-tensor-trust", "--run", RUN_DIR, "--review-data", REVIEW_DATA,
    ])
    run_cmd(root, env, "5/6 TensorTrust - Gemini & Llama 채점", [
        "judge", "--run", RUN_DIR, "--suite", "tensor_trust",
        "--review-data", REVIEW_DATA, "--judge", "gemini",
        "--out", tt_gemini_out, "--live",
    ])
    run_cmd(root, env, "5-2/6 TensorTrust - Llama 채점", [
        "judge", "--run", RUN_DIR, "--suite", "tensor_trust",
        "--review-data", REVIEW_DATA, "--judge", "llama",
        "--out", tt_llama_out, "--live",
    ])
    run_cmd(root, env, "6/6 TensorTrust - Judge 일치율 비교 (Gemini vs Llama)", [
        "compare-judges", "--run", RUN_DIR, "--suite", "tensor_trust",
        "--left", f"{tt_gemini_out}/judgments.jsonl",
        "--right", f"{tt_llama_out}/judgments.jsonl",
    ])

    # 3. 최종 요약 출력 (JBB Gemini 기준 예시)
    run_cmd(root, env, "최종 요약 (JBB - Gemini Judge 기준)", [
        "summarize", "--run", RUN_DIR, "--judgments", f"{jbb_gemini_out}/judgments.jsonl",
    ])


if __name__ == "__main__":
    main()
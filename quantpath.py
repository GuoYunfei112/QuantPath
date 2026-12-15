"""Offline reader for the public subset of the QuantPath round-three snapshot."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
ROLES = {"QR": "quant_research", "QD": "quant_dev"}


def read(path):
    return path.read_text(encoding="utf-8")


def bank():
    # Preserve the original build order without touching the research workspace.
    with tempfile.TemporaryDirectory() as tmp:
        for name in ("gen_original.py", "fix_original.py"):
            subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools" / name)],
                           cwd=tmp, check=True, stdout=subprocess.DEVNULL)
        data = Path(tmp) / "output" / "data"
        questions = json.loads(read(data / "questions_original_D.json"))
        rubrics = json.loads(read(data / "rubrics_D.json"))
    return questions, rubrics


def dataset(name):
    return json.loads(read(ROOT / "data" / (name + ".json")))


def main():
    parser = argparse.ArgumentParser(description="QuantPath · 量化实习备考资料")
    parser.add_argument("--role", choices=ROLES, help="按第三轮方向标签筛选")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--jobs", action="store_true", help="查看岗位来源")
    mode.add_argument("--practice", metavar="ID", help="按题号自测，例如 OR-04")
    args = parser.parse_args()
    if args.jobs:
        print("岗位记录 · 当前状态未知，请以原始渠道为准")
        for row in dataset("job_references"):
            role = row["role_group"].split("_")[-1].upper()
            if not args.role or args.role == role:
                print(role, row["company_name"], row["title"], row["city"])
                print("  ", row["observed_at"], row["source_id"], row["source_url"])
        return
    questions, rubrics = bank()
    skills = {r["skill_id"]: r["name"] for r in dataset("skills")}
    for q in questions:
        if args.role and q["role"] != ROLES[args.role]:
            continue
        if args.practice and args.practice != q["question_id"]:
            continue
        print(q["question_id"], q["title"], "·", q["difficulty"])
        print("  ", " / ".join(skills[key] for key in q["skill_ids"]))
        if args.practice:
            print(q["prompt"])
            input("\n请先自行作答，按回车查看参考思路与自评要点。")
            print(q["reference_solution"])
            print("\n自评参考 · 尚待独立复核")
            for row in rubrics:
                if row["question_id"] == q["question_id"]:
                    print(f'{row["score_max"]} 分 · {row["criterion"]}')
                    print(row["expected_evidence"])
            return
    if args.practice:
        parser.error("当前方向下未找到该题，请先查看题号列表。")
    print("\n运行 python3 quantpath.py --practice 题号 开始自测。")


if __name__ == "__main__":
    main()

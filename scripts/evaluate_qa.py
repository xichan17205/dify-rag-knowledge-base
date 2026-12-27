"""问答效果批量评测：读取测试记录 CSV，统计分类正确率并生成图表。

用法：python scripts/evaluate_qa.py
      python scripts/evaluate_qa.py --input data/qa_records_example.csv --output output
"""

from __future__ import annotations

import argparse
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def main() -> None:
    parser = argparse.ArgumentParser(description="批量统计问答测试记录")
    parser.add_argument("--input", default="data/qa_records_example.csv", help="测试记录 CSV")
    parser.add_argument("--output", default="output", help="统计结果输出目录")
    args = parser.parse_args()

    df = pd.read_csv(args.input, encoding="utf-8-sig")
    df.columns = [str(c).strip().lower() for c in df.columns]
    df = df.dropna(subset=["question", "category", "expected", "actual"])
    df["correct"] = df["expected"].str.strip().str.lower() == df["actual"].str.strip().str.lower()

    by_category = df.groupby("category", as_index=False).agg(
        total=("correct", "count"),
        correct_count=("correct", "sum"),
    )
    by_category["accuracy"] = (by_category["correct_count"] / by_category["total"] * 100).round(1)

    summary = {
        "总测试题数": int(len(df)),
        "回答正确数": int(df["correct"].sum()),
        "整体正确率(%)": round(float(df["correct"].mean() * 100), 1),
    }
    for cat in ["命中类", "未覆盖类"]:
        sub = df[df["category"] == cat]
        if len(sub):
            summary[f"{cat}正确率(%)"] = round(float(sub["correct"].mean() * 100), 1)

    os.makedirs(args.output, exist_ok=True)
    csv_path = os.path.join(args.output, "qa_summary.csv")
    chart_path = os.path.join(args.output, "qa_accuracy.png")
    log_path = os.path.join(args.output, "qa_eval_log.txt")

    by_category.to_csv(csv_path, index=False, encoding="utf-8-sig")
    plt.figure(figsize=(7, 4))
    plt.bar(by_category["category"], by_category["accuracy"], color="#4C78A8")
    plt.ylim(0, 100)
    plt.title("QA Accuracy by Category")
    plt.ylabel("Accuracy (%)")
    for i, v in enumerate(by_category["accuracy"]):
        plt.text(i, v + 2, f"{v}%", ha="center")
    plt.tight_layout()
    plt.savefig(chart_path, dpi=120)
    plt.close()

    lines = [f"{k}：{v}" for k, v in summary.items()]
    with open(log_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print("\n".join(lines))
    print("生成文件：", csv_path, chart_path, log_path)


if __name__ == "__main__":
    main()

"""Vẽ đồ thị từ results/timing.csv và results/counts.csv (không cần chạy lại giải thuật).

Chạy từ thư mục gốc:   python -m scripts.plot_results
Cần: pandas, matplotlib   (pip install pandas matplotlib)

Sinh ra trong results/plots/:
    time_<kind>.png     : thời gian TB (ms) theo n, thanh sai số = độ lệch chuẩn qua 5 bộ dữ liệu,
                          kèm đường lý thuyết (nét đứt) đã nhân hằng số phù hợp. Thang log-log.
    time_all_kinds.png  : cả 3 kiểu dữ liệu cạnh nhau (cùng trục, dễ so sánh)
    ops_cmp.png         : số lần so sánh của 2 bản chia để trị (n log^2 n vs n log n) trên từng kiểu
    grid_expectation.png: lưới băm: số lần xây lại ~ 2 ln n, tổng điểm chèn lại / n <= 2 (phân tích kỳ vọng)
và results/summary.csv (TB, độ lệch chuẩn từng (giải thuật, kiểu, n)) để dán vào báo cáo.

Hằng số của đường lý thuyết: lấy trung vị của (thời gian thật / hàm lý thuyết) trên các n >= FIT_FROM,
để bỏ qua các n nhỏ (nhiễu đo và hằng số cố định chiếm ưu thế).
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(ROOT, "results")
PLOTS = os.path.join(RESULTS, "plots")
FIT_FROM = 2000

# tên hiển thị, hàm lý thuyết, màu
ALGOS = {
    "brute":     ("Vét cạn  O(n²)",             lambda n: n ** 2,                    "tab:red"),
    "dc_nlog2n": ("Chia để trị  O(n log² n)",   lambda n: n * np.log2(n) ** 2,       "tab:orange"),
    "dc_nlogn":  ("Chia để trị  O(n log n)",    lambda n: n * np.log2(n),            "tab:blue"),
    "grid":      ("Lưới băm ngẫu nhiên  E[O(n)]", lambda n: n,                       "tab:green"),
}
KIND_TITLE = {
    "uniform": "Dữ liệu ngẫu nhiên đều",
    "thin_band": "Dữ liệu dải mỏng (xấu nhất của O(n log² n))",
    "clustered": "Dữ liệu tụ thành cụm",
}


def theory_const(ns, ys, f):
    ns, ys = np.asarray(ns, float), np.asarray(ys, float)
    mask = ns >= FIT_FROM
    if not mask.any():
        mask = np.ones_like(ns, bool)
    return float(np.median(ys[mask] / f(ns[mask])))


def draw_time(ax, summ, kind, legend=True):
    for algo, (label, f, color) in ALGOS.items():
        s = summ[(summ.algo == algo) & (summ.kind == kind)].sort_values("n")
        if s.empty:
            continue
        ax.errorbar(s.n, s["mean_ms"], yerr=s["std_ms"], fmt="o-", color=color, capsize=3,
                    ms=4, lw=1.3, label=label)
        c = theory_const(s.n, s["mean_ms"], f)
        grid_n = np.geomspace(s.n.min(), s.n.max(), 100)
        ax.plot(grid_n, c * f(grid_n), "--", color=color, lw=1, alpha=0.7)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("Kích thước đầu vào n (số điểm)")
    ax.set_ylabel("Thời gian chạy trung bình (ms)")
    ax.set_title(KIND_TITLE.get(kind, kind), fontsize=10)
    ax.grid(True, which="both", alpha=0.25)
    if legend:
        ax.legend(fontsize=8)


def main():
    t = pd.read_csv(os.path.join(RESULTS, "timing.csv"))
    c = pd.read_csv(os.path.join(RESULTS, "counts.csv"))
    os.makedirs(PLOTS, exist_ok=True)

    t["ms"] = t.seconds * 1000
    summ = (t.groupby(["algo", "kind", "n"]).ms.agg(["mean", "std", "count"])
              .rename(columns={"mean": "mean_ms", "std": "std_ms", "count": "runs"}).reset_index())
    summ.to_csv(os.path.join(RESULTS, "summary.csv"), index=False)
    kinds = [k for k in KIND_TITLE if k in set(summ.kind)] + \
            [k for k in sorted(set(summ.kind)) if k not in KIND_TITLE]

    # --- 1. thời gian: mỗi kiểu một hình ---
    for kind in kinds:
        fig, ax = plt.subplots(figsize=(7, 5))
        draw_time(ax, summ, kind)
        fig.suptitle("Thời gian chạy: thực nghiệm (nét liền) và lý thuyết (nét đứt)", fontsize=9, y=0.995)
        fig.tight_layout()
        fig.savefig(os.path.join(PLOTS, f"time_{kind}.png"), dpi=150)
        plt.close(fig)

    # --- 2. thời gian: các kiểu cạnh nhau, chung trục y ---
    fig, axes = plt.subplots(1, len(kinds), figsize=(5.2 * len(kinds), 4.8), sharey=True)
    for i, (ax, kind) in enumerate(zip(np.atleast_1d(axes), kinds)):
        draw_time(ax, summ, kind, legend=(i == 0))
        if i > 0:
            ax.set_ylabel("")
    fig.tight_layout()
    fig.savefig(os.path.join(PLOTS, "time_all_kinds.png"), dpi=150)
    plt.close(fig)

    # --- 3. số lần so sánh của 2 bản chia để trị ---
    cm = c.groupby(["algo", "kind", "n"]).mean(numeric_only=True).reset_index()
    fig, axes = plt.subplots(1, len(kinds), figsize=(5.2 * len(kinds), 4.6), sharey=True)
    for i, (ax, kind) in enumerate(zip(np.atleast_1d(axes), kinds)):
        for algo in ("dc_nlog2n", "dc_nlogn"):
            label, f, color = ALGOS[algo]
            s = cm[(cm.algo == algo) & (cm.kind == kind)].sort_values("n")
            ax.plot(s.n, s["cmp"], "o-", color=color, ms=4, label=label)
            k = theory_const(s.n, s["cmp"], f)
            gn = np.geomspace(s.n.min(), s.n.max(), 100)
            ax.plot(gn, k * f(gn), "--", color=color, lw=1, alpha=0.7)
        ax.set_xscale("log"); ax.set_yscale("log")
        ax.set_xlabel("n"); ax.set_title(KIND_TITLE.get(kind, kind), fontsize=10)
        ax.grid(True, which="both", alpha=0.25)
        if i == 0:
            ax.set_ylabel("Số lần so sánh (sắp xếp / trộn)")
            ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(PLOTS, "ops_cmp.png"), dpi=150)
    plt.close(fig)

    # --- 4. lưới băm: kiểm chứng phân tích kỳ vọng ---
    g = cm[cm.algo == "grid"]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.6))
    for kind in kinds:
        s = g[g.kind == kind].sort_values("n")
        a1.plot(s.n, s.rebuild, "o-", ms=4, label=KIND_TITLE.get(kind, kind).split("(")[0].strip())
        a2.plot(s.n, s.moved / s.n, "o-", ms=4, label=KIND_TITLE.get(kind, kind).split("(")[0].strip())
    ns = np.geomspace(g.n.min(), g.n.max(), 100)
    a1.plot(ns, 2 * np.log(ns), "k--", lw=1.2, label="2·ln n (lý thuyết)")
    a1.set_xscale("log"); a1.set_xlabel("n"); a1.set_ylabel("Số lần phải xây lại lưới")
    a1.set_title("Số lần xây lại lưới tăng theo log n", fontsize=10)
    a2.axhline(2, color="k", ls="--", lw=1.2, label="2 (cận lý thuyết)")
    a2.set_xscale("log"); a2.set_xlabel("n"); a2.set_ylabel("Tổng điểm chèn lại / n")
    a2.set_title("Tổng chi phí xây lại xấp xỉ 2n  →  O(n)", fontsize=10)
    for ax in (a1, a2):
        ax.grid(True, which="both", alpha=0.25); ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(PLOTS, "grid_expectation.png"), dpi=150)
    plt.close(fig)

    print("Đã ghi đồ thị vào", PLOTS)
    print("Đã ghi", os.path.join(RESULTS, "summary.csv"))


if __name__ == "__main__":
    main()
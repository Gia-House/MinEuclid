"""Đo thực nghiệm: chạy mọi giải thuật trong shared/registry.py trên bộ dữ liệu tests/data/.

Chạy từ thư mục gốc:
    python -m scripts.gen_data            # (1 lần) sinh dữ liệu
    python -m scripts.run_benchmark       # đo, ghi results/timing.csv và results/counts.csv

Tuỳ chọn:
    --repeats R        số lần đo lặp lại trên MỖI bộ dữ liệu (mặc định 1;
                       mỗi mức n có 5 bộ nên đã có 5 lần đo trên 5 dữ liệu khác nhau)
    --brute-max N      vét cạn chỉ chạy với n <= N (mặc định 20000)
    --max-n N          bỏ mọi mức n > N (dùng để chạy thử cho nhanh)
    --kinds a b ...    chỉ chạy các kiểu dữ liệu này (mặc định: tất cả trong manifest)
    --algos a b ...    chỉ chạy các giải thuật này (mặc định: tất cả trong registry)

Hai file kết quả:
    timing.csv : algo, kind, n, dataset, repeat, seconds, d
                 -> thời gian chạy THẬT (không bật counter, tắt GC trong lúc đo)
    counts.csv : algo, kind, n, dataset, dist, cmp, rebuild, moved
                 -> số phép toán (chạy riêng 1 lần có counter). Vét cạn lấy công thức n(n-1)/2.

Đo xong, script tự kiểm tra: trên cùng một bộ dữ liệu, mọi giải thuật phải ra cùng khoảng cách.
"""
import argparse
import csv
import gc
import inspect
import math
import os
import time

from shared.datasets import iter_datasets, load_manifest
from shared.registry import load_algos

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(ROOT, "results")
COUNT_KEYS = ["dist", "cmp", "rebuild", "moved"]


def call(f, points, counter=None, seed=None):
    """Gọi giải thuật; chỉ truyền seed cho giải thuật nhận seed (lưới băm)."""
    kw = {}
    if seed is not None and "seed" in inspect.signature(f).parameters:
        kw["seed"] = seed
    return f(points, counter, **kw) if counter is not None else f(points, **kw)


def time_once(f, points, seed):
    gc.collect()
    gc.disable()                       # tránh GC chen ngang giữa lúc đo
    try:
        t0 = time.perf_counter()
        res = call(f, points, seed=seed)
        dt = time.perf_counter() - t0
    finally:
        gc.enable()
    return dt, res[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeats", type=int, default=1)
    ap.add_argument("--brute-max", type=int, default=20000)
    ap.add_argument("--max-n", type=int, default=None)
    ap.add_argument("--kinds", nargs="*", default=None)
    ap.add_argument("--algos", nargs="*", default=None)
    ap.add_argument("--out", default=RESULTS)
    args = ap.parse_args()

    algos, missing = load_algos()
    for name, why in missing:
        print(f"CHƯA NẠP ĐƯỢC {name}: {why}")
    if args.algos:
        algos = {k: v for k, v in algos.items() if k in args.algos}
    print("Giải thuật sẽ đo:", ", ".join(algos))

    os.makedirs(args.out, exist_ok=True)
    f_time = open(os.path.join(args.out, "timing.csv"), "w", newline="", encoding="utf-8")
    f_cnt = open(os.path.join(args.out, "counts.csv"), "w", newline="", encoding="utf-8")
    w_time, w_cnt = csv.writer(f_time), csv.writer(f_cnt)
    w_time.writerow(["algo", "kind", "n", "dataset", "repeat", "seconds", "d"])
    w_cnt.writerow(["algo", "kind", "n", "dataset"] + COUNT_KEYS)

    total = len(load_manifest()["datasets"])
    done = 0
    t_start = time.perf_counter()
    for entry, pts in iter_datasets(kinds=args.kinds, max_n=args.max_n):
        n, kind, idx, base_seed = entry["n"], entry["kind"], entry["index"], entry["seed"]
        distances = {}
        for name, f in algos.items():
            if name == "brute" and n > args.brute_max:
                continue
            # --- đo thời gian (không counter) ---
            for r in range(args.repeats):
                dt, d = time_once(f, pts, seed=base_seed + r)
                distances[name] = d
                w_time.writerow([name, kind, n, idx, r, f"{dt:.9f}", repr(d)])
            # --- đếm phép toán (1 lần, có counter) ---
            if name == "brute":
                c = {"dist": n * (n - 1) // 2}          # công thức, đã được test_dc kiểm tra
            else:
                c = {}
                call(f, pts, counter=c, seed=base_seed)
            w_cnt.writerow([name, kind, n, idx] + [c.get(k, 0) for k in COUNT_KEYS])
        f_time.flush(); f_cnt.flush()

        # kiểm tra chéo: mọi giải thuật cùng ra một khoảng cách trên cùng một bộ dữ liệu
        ds = list(distances.values())
        assert all(math.isclose(ds[0], x, rel_tol=1e-12, abs_tol=1e-12) for x in ds), \
            f"LỆCH KẾT QUẢ trên {entry['file']}: {distances}"

        done += 1
        print(f"  [{done}/{total}] {entry['file']:<28} ({time.perf_counter() - t_start:6.1f}s)", flush=True)

    f_time.close(); f_cnt.close()
    print(f"Xong. Đã ghi {os.path.join(args.out, 'timing.csv')} và counts.csv")


if __name__ == "__main__":
    main()
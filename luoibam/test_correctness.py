"""Kiểm thử RIÊNG của lưới băm (phần chung đã có tests/test_all.py lo).

Chạy từ thư mục gốc MinEuclid/:   python -m luoibam.test_correctness

Ở đây chỉ kiểm những thứ đặc thù của giải thuật ngẫu nhiên:
  1. Đổi seed (đổi thứ tự xáo) không được làm đổi khoảng cách tìm được.
  2. Cùng seed thì cùng kết quả (tái lập được).
  3. Số lần xây lại lưới và tổng điểm chèn lại khớp phân tích kỳ vọng (2/i  ->  O(n)).
"""
import math
import random

from shared.brute_force import closest_pair_brute
from shared.generators import (gen_clustered, gen_integer_small, gen_thin_band, gen_uniform)
from luoibam.closest_pair_grid import closest_pair_grid


def test_seed_independence():
    rng = random.Random(2024)
    for gen in (gen_uniform, gen_integer_small, gen_clustered, gen_thin_band):
        for n in (2, 3, 10, 100, 1000):
            pts = gen(n, rng)
            ref = closest_pair_brute(pts)[0]
            for seed in range(30):
                d, (p, q) = closest_pair_grid(pts, seed=seed)
                assert math.isclose(d, ref, rel_tol=1e-12, abs_tol=1e-12), (gen.__name__, n, seed, d, ref)
                assert math.isclose(math.dist(p, q), d, rel_tol=1e-12, abs_tol=1e-12)
    print("Đổi seed không đổi đáp án: OK")


def test_reproducible():
    pts = gen_uniform(500, random.Random(1))
    c1, c2 = {}, {}
    r1 = closest_pair_grid(pts, c1, seed=99)
    r2 = closest_pair_grid(pts, c2, seed=99)
    assert r1 == r2 and c1 == c2
    print("Cùng seed -> cùng kết quả: OK")


def test_expectation(n=20000, runs=20):
    """Kỳ vọng số lần xây lại ~ sum(2/i) ~ 2 ln n; tổng điểm chèn lại <= ~2n.
    Dùng ngưỡng nới (x1.5) vì đây là trung bình của biến ngẫu nhiên."""
    pts = gen_uniform(n, random.Random(5))
    rebuild = moved = 0
    for s in range(runs):
        c = {}
        closest_pair_grid(pts, c, seed=s)
        rebuild += c["rebuild"]
        moved += c["moved"]
    rebuild /= runs
    moved /= runs
    print(f"n={n}: rebuild TB={rebuild:.1f} (2 ln n = {2 * math.log(n):.1f}), moved/n = {moved / n:.2f}")
    assert rebuild <= 1.5 * 2 * math.log(n)
    assert moved <= 1.5 * 2 * n
    print("Số lần xây lại và tổng chi phí khớp phân tích kỳ vọng: OK")


if __name__ == "__main__":
    test_seed_independence()
    test_reproducible()
    test_expectation()
    print("OK: lưới băm qua tất cả test riêng")
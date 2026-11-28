"""Giải thuật 3: Ngẫu nhiên dùng lưới băm (Rabin) cho bài toán cặp điểm gần nhất. Kỳ vọng O(n).

Giao diện chung của nhóm (xem shared/registry.py):
  - points : list các tuple (x, y); hàm KHÔNG sửa list này
  - trả về (d, (p, q)), hoặc None nếu n < 2
  - counter: None hoặc dict. Nếu là dict thì cộng dồn:
        counter["dist"]    : số lần tính khoảng cách              (bắt buộc theo luật giao diện)
        counter["rebuild"] : số lần phải xây lại lưới             (thêm, để kiểm chứng xác suất 2/i)
        counter["moved"]   : tổng số điểm được chèn lại khi xây lưới (thêm, để kiểm chứng tổng chi phí O(n))
  - seed   : seed cho bước xáo trộn (None = ngẫu nhiên thật)
"""
import math
import random


def cell(p, delta):
    """Ô chứa điểm p khi lưới có cạnh delta. Dùng floor để đúng với toạ độ âm."""
    return (math.floor(p[0] / delta), math.floor(p[1] / delta))


def build_grid(points, delta):
    """Xây lưới băm: khoá là ô (cx, cy), giá trị là danh sách điểm trong ô."""
    grid = {}
    for p in points:
        grid.setdefault(cell(p, delta), []).append(p)
    return grid


def closest_pair_grid(points, counter=None, seed=None):
    n = len(points)
    if n < 2:
        return None

    pts = list(points)                  # xáo trên BẢN SAO, không sửa đầu vào
    random.Random(seed).shuffle(pts)

    # Hai điểm đầu: khởi tạo delta và lưới. Lần tính khoảng cách này cũng phải được đếm.
    if counter is not None:
        counter["dist"] = counter.get("dist", 0) + 1
    delta = math.dist(pts[0], pts[1])
    best = (pts[0], pts[1])
    if delta == 0:                      # điểm trùng nhau: không thể nhỏ hơn 0
        return 0.0, best
    grid = build_grid(pts[:2], delta)

    # Pseudocode: i = 3..n (đánh số từ 1)  <=>  Python: i = 2..n-1 (đánh số từ 0)
    for i in range(2, n):
        p = pts[i]
        cx, cy = cell(p, delta)

        dmin = math.inf
        cand = None
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for q in grid.get((cx + dx, cy + dy), ()):
                    if counter is not None:
                        counter["dist"] = counter.get("dist", 0) + 1
                    d = math.dist(p, q)
                    if d < dmin:
                        dmin = d
                        cand = (p, q)

        if dmin < delta:                # tìm được cặp gần hơn -> xây lại lưới
            delta = dmin
            best = cand
            if delta == 0:
                return 0.0, best
            grid = build_grid(pts[:i + 1], delta)
            if counter is not None:
                counter["rebuild"] = counter.get("rebuild", 0) + 1
                counter["moved"] = counter.get("moved", 0) + (i + 1)
        else:                           # delta giữ nguyên -> chỉ chèn điểm mới
            grid.setdefault((cx, cy), []).append(p)

    return delta, best
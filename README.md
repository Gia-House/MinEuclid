# MinEuclid – Đề 12: Cặp điểm gần nhất

Bài tập lớn môn Phân tích và Thiết kế Thuật toán. Cho n điểm trên mặt phẳng, tìm hai điểm có khoảng cách Euclid nhỏ nhất.

Nhóm cài đặt 3 giải thuật bằng Python, kiểm thử tính đúng, rồi đo thực nghiệm so với lý thuyết:

| Giải thuật | Thời gian | Người làm |
|---|---|---|
| Vét cạn | O(n²) | A |
| Chia để trị, sắp lại theo y mỗi bước | O(n log² n) | A |
| Chia để trị, sắp theo y một lần | O(n log n) | A |
| Ngẫu nhiên, lưới băm | kỳ vọng O(n) | B |

## 1. Cấu trúc thư mục

```
MinEuclid/
├── shared/            # dùng chung cả nhóm
│   ├── brute_force.py     # vét cạn, cũng là đáp án chuẩn khi kiểm thử
│   ├── registry.py        # danh sách giải thuật + luật giao diện (thêm giải thuật ở đây)
│   ├── generators.py      # các hàm sinh dữ liệu gen_*(n, rng)
│   └── datasets.py        # đọc/ghi bộ dữ liệu đo (cho script đo)
├── chiadetri/         # phần của A
│   ├── divide_conquer.py  # 2 bản chia để trị
│   └── test_dc.py         # kiểm thử so khớp với vét cạn
├── luoibam/           # phần của B (lưới băm + kiểm thử của B)
├── tests/
│   ├── test_all.py        # bộ kiểm thử chung cho mọi giải thuật
│   └── data/              # dữ liệu đo do scripts/gen_data.py sinh, seed cố định
├── scripts/
│   ├── gen_data.py        # sinh dữ liệu đo
│   ├── run_benchmark.py   # đo thời gian và đếm phép toán, ghi CSV
│   └── plot_results.py    # vẽ đồ thị từ CSV
└── results/           # timing.csv, counts.csv, summary.csv, plots/
```

## 2. Môi trường

- Python 3.13 (cần từ 3.8 trở lên vì dùng `math.dist`).
- Máy đo: 12th Gen Intel(R) Core(TM) i7-12700H, Windows 11.
  Khi đo: cắm sạc, đóng các ứng dụng khác, không thao tác trên máy.
- Kiểm thử chỉ dùng thư viện chuẩn, không cần cài thêm.
- Đo và vẽ đồ thị cần: `pip install pandas matplotlib`
  (phiên bản đã dùng: pandas 3.1.1, matplotlib 3.11.2).

## 3. Giao diện chung của các hàm

Mọi giải thuật dùng cùng một kiểu gọi:

```python
from shared.brute_force import closest_pair_brute
from chiadetri.divide_conquer import closest_pair_dc_nlog2n, closest_pair_dc_nlogn

points = [(0, 0), (5, 5), (1, 1), (9, 2)]     # list các tuple (x, y)
d, (p, q) = closest_pair_dc_nlogn(points)     # d = khoảng cách nhỏ nhất, (p, q) = cặp điểm
```

- Đầu vào: list các tuple `(x, y)`.
- Đầu ra: `(khoảng_cách, (điểm_1, điểm_2))`, hoặc `None` nếu có ít hơn 2 điểm.
- Khi có nhiều cặp cùng khoảng cách nhỏ nhất, các giải thuật có thể trả về cặp khác nhau. Vì vậy khi kiểm thử ta so **khoảng cách**, không so cặp điểm.

### Bộ đếm phép toán

Mỗi hàm nhận thêm tham số `counter=None`, là một dict. Truyền `{}` vào thì hàm đếm số lần thực hiện từng loại phép toán:

```python
counter = {}
closest_pair_dc_nlogn(points, counter)
print(counter)    # ví dụ {'cmp': 12, 'dist': 5}
```

| Khóa | Ý nghĩa | Giải thuật có đếm |
|---|---|---|
| `"dist"` | số lần tính khoảng cách | cả 4 |
| `"rebuild"` | số lần phải xây lại lưới | lưới băm |
| `"moved"`   | tổng số điểm được chèn lại khi xây lưới | lưới băm |
| `"cmp"` | số lần so sánh khi sắp xếp hoặc trộn (gồm cả lần sắp theo x ban đầu) | 2 bản chia để trị |

`lưới băm có thêm tham số seed=None, chữ ký là closest_pair_grid(points, counter=None, seed=None)`

Để `counter=None` thì hàm không đếm và chạy nhanh hơn. Vì vậy khi đo thời gian không truyền `counter`, còn khi đếm phép toán thì chạy riêng một lần có `counter`.

## 4. Cách chạy

Luôn chạy từ thư mục gốc `MinEuclid/`, theo dạng `python -m`:

```
python -m tests.test_all           # kiểm thử chung: mọi giải thuật trong shared/registry.py
python -m chiadetri.test_dc        # kiểm thử riêng của chia để trị (gồm kiểm tra bộ đếm cmp)
```

Kết quả mong đợi: dòng `OK: ... đều qua`.

Thêm giải thuật vào bộ kiểm thử chung: chỉ cần thêm một dòng `("tên", "module", "hàm")` vào `ALGO_SPECS` trong `shared/registry.py`. Luật giao diện mà giải thuật phải tuân theo được ghi ở đầu file đó và được `tests/test_all.py` kiểm tra tự động.

```
python -m scripts.gen_data           # sinh dữ liệu đo vào tests/data/ (khoảng 3 giây, 72 MB)
python -m luoibam.test_correctness   # kiểm thử riêng của lưới băm
python -m scripts.run_benchmark      # đo, ghi results/timing.csv và results/counts.csv
python -m scripts.plot_results       # vẽ đồ thị vào results/plots/
```


### Dữ liệu đo

`scripts/gen_data.py` sinh 150 bộ dữ liệu: 3 kiểu × 10 mức n × 5 bộ mỗi mức.

- Kiểu: `uniform` (ngẫu nhiên đều), `thin_band` (dải mỏng, trường hợp xấu nhất của chia để trị O(n log² n)) và `clustered` (tụ thành cụm).
- Mức n: 100, 200, 500, 1000, 2000, 5000, 10000, 20000, 50000, 100000. Vét cạn chỉ chạy đến n = 20000.
- Seed cố định (xem `manifest.json` trong thư mục dữ liệu). Chạy lại script luôn ra đúng cùng dữ liệu, từng byte.
- Thư mục `tests/data/` nặng khoảng 107 MB nên được bỏ qua trong git (`.gitignore`); ai cần thì chạy script để tạo lại.
Đọc dữ liệu trong code (dùng cho script đo):

```python
from shared.datasets import iter_datasets
for entry, points in iter_datasets(kinds=["uniform"], max_n=10000):
    ...   # entry = {"kind", "n", "index", "seed", "file"}
```

Không chạy trực tiếp `python chiadetri/test_dc.py`, vì Python sẽ không tìm thấy thư mục `shared`.

## 5. Kiểm thử tính đúng

Vét cạn là đáp án chuẩn (đơn giản nhất nên ít sai nhất). Với mỗi bộ dữ liệu, chạy giải thuật cần kiểm tra rồi so khoảng cách với vét cạn bằng `math.isclose`, đồng thời kiểm tra cặp điểm trả về có khoảng cách đúng bằng giá trị báo.

Bộ kiểm thử gồm:
- Test biên: rỗng, 1 điểm, 2 điểm, 3 điểm, điểm trùng, toạ độ âm, cặp gần nhất cắt đường chia, nhiều điểm nằm đúng trên đường chia.
- Test ngẫu nhiên, seed cố định, n từ 2 đến 1000, 6 kiểu dữ liệu: đều, số nguyên nhỏ, thẳng hàng, cùng x, cụm, dải mỏng.
- Test bộ đếm: vét cạn đếm đúng n(n-1)/2 lần; bật bộ đếm không làm đổi kết quả.
- Test riêng của lưới băm (`luoibam/test_correctness.py`): đổi seed không đổi đáp án, cùng seed cho cùng kết quả, số lần xây lại lưới và tổng điểm chèn lại khớp phân tích kỳ vọng (2·ln n và ≤ 2n).

Kiểm thử qua nghĩa là chưa tìm ra input nào làm code sai. Tính đúng cho mọi input được chứng minh trong báo cáo.

## 6. Thực nghiệm

**Thiết kế bộ test.** Dữ liệu do `scripts/gen_data.py` sinh với seed cố định:

| Kiểu | Mô tả | Ý nghĩa |
|---|---|---|
| `uniform` | điểm ngẫu nhiên đều trong [-1000, 1000]² | trường hợp thường |
| `thin_band` | x trong [0, 10⁻⁹], y rải đều trong [0, 1] | trường hợp xấu nhất của chia để trị O(n log² n) |
| `clustered` | điểm dồn thành 5 cụm (độ lệch chuẩn 1) | khoảng cách nhỏ nhất rất bé so với kích thước dữ liệu, kiểm tra lưới băm |

- 10 mức n: 100, 200, 500, 1000, 2000, 5000, 10000, 20000, 50000, 100000.
  Vét cạn (O(n²)) chỉ chạy đến n = 20000 nên có 8 mức (100 đến 20000);
  ba giải thuật còn lại chạy đủ 10 mức.
- Mỗi (kiểu, n) có 5 bộ dữ liệu khác nhau, mỗi bộ đo 1 lần, nên mỗi điểm trên
  đồ thị là trung bình của 5 lần đo; thanh sai số là độ lệch chuẩn của 5 lần đó.
- Seed: `make_seed(kind_id, n, index) = BASE_SEED + kind_id·10⁸ + n·10 + index`
  với `BASE_SEED = 20261115`, `kind_id` = 0, 1, 2 cho uniform, thin_band, clustered.
  Chạy lại `gen_data` luôn ra đúng cùng dữ liệu. Với lưới băm, seed của bước
  xáo trộn là seed của bộ dữ liệu.

**Cách đo.** `scripts/run_benchmark.py` đo bằng `time.perf_counter`, gọi
`gc.collect()` trước mỗi lần đo và tắt GC trong lúc đo, không bật bộ đếm
(để không làm chậm). Số phép toán được đếm trong một lần chạy riêng có `counter`.
Sau mỗi bộ dữ liệu, script kiểm tra mọi giải thuật cho cùng khoảng cách.

**Các file kết quả** (trong `results/`):
- `timing.csv`: `algo, kind, n, dataset, repeat, seconds, d` (thời gian từng lần đo, giây).
- `counts.csv`: `algo, kind, n, dataset, dist, cmp, rebuild, moved` (số phép toán;
  vét cạn lấy công thức n(n-1)/2).
- `summary.csv`: trung bình, độ lệch chuẩn (ms) và số lần đo của từng (giải thuật, kiểu, n).
- `plots/`: đồ thị do `scripts/plot_results.py` vẽ từ CSV.

**Cách đọc đồ thị.** Thang log-log, nét liền là thực nghiệm, nét đứt là đường
lý thuyết nhân hằng số (trung vị của thời gian/hàm lý thuyết trên các n ≥ 2000).

**Lưu ý khi đọc kết quả.** Về số phép so sánh (`counts.csv`, `ops_cmp.png`), trên dữ liệu đều hai bản chia để trị gần bằng nhau (tỉ lệ ≈ 0,99 ở n = 100000), còn trên dải mỏng bản O(n log² n) tốn nhiều hơn rõ rệt và tỉ lệ tăng theo n (2,1 → 3,3 → 4,3 tại n = 100, 2000, 100000), đúng với việc dư một thừa số log n. Về thời gian chạy thật thì khác: bản O(n log n) tự trộn bằng vòng lặp Python nên có hằng số lớn, còn bản O(n log² n) dùng hàm `sorted` viết bằng C, nên trong khoảng n đã đo bản O(n log² n) không chậm hơn (trên dữ liệu đều còn nhanh hơn). Vì vậy đồ thị số phép toán thể hiện đúng lý thuyết, còn đồ thị thời gian thể hiện ảnh hưởng của hằng số cài đặt.

## 7. Nguồn tham khảo và công cụ AI

- Có dùng Claude (Anthropic) để hỗ trợ viết khung code chia để trị, bộ kiểm thử và giải thích thuật toán. Các thành viên đã đọc, chạy lại và hiểu mã nguồn của phần mình phụ trách.
- Có dùng Claude (Anthropic) để hỗ trợ: giải thích giải thuật lưới băm và chứng minh kỳ vọng O(n) (xác suất 2/i), viết bản đầu của mã lưới băm, script đo thời gian và script vẽ đồ thị, rà soát việc ghép mã giữa hai thành viên. Các thành viên đã đọc, chạy lại và hiểu mã nguồn của phần mình phụ trách.
- *(Bổ sung giáo trình, bài viết, bài luyện tập CSES/SPOJ... đã dùng)*

## 8. Phân công

| Hạng mục | A | B |
|---|---|---|
| Giải thuật | Vét cạn, chia để trị (2 bản) | Lưới băm |
| Kiểm thử | Bộ so khớp chung | Kiểm thử lưới băm |
| Đo và vẽ | | Script đo, vẽ đồ thị, xuất CSV |
| Báo cáo | Mục 1–4 | Mục 5–8 |

*(Điền họ tên và mã số sinh viên của A và B.)*
| Thành viên | Họ tên | MSSV |
|---|---|---|
| A | [họ tên] | [MSSV] |
| B | Trịnh Gia Hào | 2351050040 |

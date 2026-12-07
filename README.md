# STLab03 – Unit Testing & Assertions (EduParking)

- **Sinh viên:** Phạm Ngọc Hào
- **MSSV:** 23110146
- **Học phần:** Software Testing
- **GitHub:** https://github.com/phnghao

---

## 1. Giới thiệu bài toán EduParking

**EduParking** là ứng dụng quản lý bãi giữ xe trong bộ nhớ (in-memory) của trường học, gồm 2 phần chính tương ứng với **12 requirements (`REQ-01` → `REQ-12`)**:

- **Hàm thuần (Stateless):**
  - `is_valid_plate(plate)` (`REQ-01`): kiểm tra định dạng biển số `NNL-NNNNN` (2 số, 1 chữ hoa, gạch nối, 5 số).
  - `parked_hours(time_in, time_out)` (`REQ-02`): làm tròn lên theo giờ, tối thiểu 1 giờ, đúng 60 phút tính 1 giờ; báo `INVALID_TIME` nếu giờ ra trước giờ vào.
  - `parking_fee(vehicle, hours)` (`REQ-03`, `REQ-04`): tính phí gửi xe `MOTORBIKE` (5.000đ cho 4 giờ đầu, +2.000đ/giờ, tối đa 30.000đ) và `CAR` (20.000đ cho 2 giờ đầu, +10.000đ/giờ, tối đa 200.000đ); báo `INVALID_HOURS` hoặc `INVALID_VEHICLE`.
  - `occupancy_rate(occupied, capacity)` (`REQ-05`): tính phần trăm lấp đầy `occupied / capacity * 100`; báo `INVALID_CAPACITY` nếu `capacity <= 0`.
- **Lớp có state (`ParkingLot`):**
  - `can_enter(plate)` (`REQ-06`): hợp lệ khi đúng biển số, không nằm trong `blacklist`, và nợ dưới `100.000đ`.
  - `check_in(plate, vehicle, time_in)` (`REQ-04`, `REQ-06`, `REQ-07`, `REQ-08`, `REQ-09`): kiểm tra theo thứ tự `NOT_ALLOWED` → `INVALID_VEHICLE` → `LOT_FULL` → `ALREADY_INSIDE`.
  - `check_out(plate, time_out, lost_ticket=False)` (`REQ-10`, `REQ-11`, `REQ-12`): kiểm tra `NOT_INSIDE`, tính phí + phụ thu mất vé `50.000đ` (nếu có), cộng dồn vào `revenue`, giảm `occupied` và xóa xe khỏi `inside`.

---

## 2. Cấu trúc thư mục

```text
STLAB03/
├── parking_app_v1.py                    # Mã nguồn gốc EduParking v1 (giữ làm bằng chứng)
├── parking_app.py                       # Mã nguồn EduParking v2 sau khi sửa 4 defect
├── test_parking_functions.py            # Unit test cho REQ-01 → REQ-05 (49 test cases)
├── test_parking_lot.py                  # Unit test cho REQ-06 → REQ-12 (27 test cases, dùng setup_method)
├── test_report.py                       # Script tự động chạy pytest & xuất report (XML, CSV, XLSX, HTML, PNG)
├── 23110146_PhamNgocHao_STLab03.ipynb   # Notebook đã chạy đầy đủ output từ Bước 1 đến Mutation Testing
├── 23110146_PhamNgocHao_STLab03_Report.md # Báo cáo chi tiết 4 Phần (dùng xuất PDF)
├── requirements.txt                     # Danh sách thư viện cần thiết
├── README.md                            # Tài liệu hướng dẫn repository
└── reports/
    ├── v1/                              # Kết quả chạy trên EduParking v1 (66 PASS / 10 FAIL)
    └── v2/                              # Kết quả regression trên EduParking v2 (76 PASS / 0 FAIL)
```

---

## 3. Hướng dẫn cài đặt và chạy lại từ môi trường sạch

```bash
# 1. Tạo môi trường ảo và cài thư viện
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. Chạy toàn bộ unit test và kiểm tra độ phủ (line & branch coverage)
python -m pytest -p no:cacheprovider -v --cov=parking_app --cov-branch --cov-report=term-missing test_parking_functions.py test_parking_lot.py

# 3. Xuất lại Test Report cho v2 (Excel, HTML, CSV, JUnit XML, PNG)
python -c '
from test_report import build_report
REQUIREMENTS = {
    "REQ-01": "Biển số đúng dạng NNL-NNNNN (2 số, 1 chữ hoa, gạch nối, 5 số), ví dụ 59A-12345",
    "REQ-02": "Giờ gửi làm tròn LÊN theo giờ, tối thiểu 1 giờ; đúng 60 phút tính 1 giờ; giờ ra trước giờ vào báo INVALID_TIME",
    "REQ-03": "MOTORBIKE: 5.000đ cho 4 giờ đầu, thêm 2.000đ/giờ, tối đa 30.000đ; số giờ < 1 báo INVALID_HOURS",
    "REQ-04": "CAR: 20.000đ cho 2 giờ đầu, thêm 10.000đ/giờ, tối đa 200.000đ; loại xe khác báo INVALID_VEHICLE (cả khi check-in)",
    "REQ-05": "Tỉ lệ lấp đầy = số xe / sức chứa × 100; sức chứa ≤ 0 báo INVALID_CAPACITY",
    "REQ-06": "Được vào khi: biển số hợp lệ, không trong danh sách đen, nợ DƯỚI 100.000đ; ngược lại check-in báo NOT_ALLOWED",
    "REQ-07": "Check-in thành công: ghi nhận xe, số xe trong bãi tăng 1",
    "REQ-08": "Bãi đầy báo LOT_FULL; dữ liệu không đổi",
    "REQ-09": "Xe đang ở trong bãi check-in lại báo ALREADY_INSIDE; số xe không đổi",
    "REQ-10": "Check-out: trả về phí, số xe giảm 1, xóa xe khỏi bãi, doanh thu CỘNG DỒN",
    "REQ-11": "Check-out xe không có trong bãi báo NOT_INSIDE",
    "REQ-12": "Mất vé: cộng phụ thu 50.000đ vào phí VÀ vào doanh thu",
}
build_report("EduParking v2", "parking_app", ["test_parking_functions.py", "test_parking_lot.py"], REQUIREMENTS, "reports/v2")
'
```

*(Hoặc mở và chạy lại toàn bộ notebook `23110146_PhamNgocHao_STLab03.ipynb` từ đầu đến cuối.)*

---

## 4. Tóm tắt kết quả v1 vs v2 & Danh sách Defect đã sửa

| Chỉ số | EduParking v1 | EduParking v2 |
| --- | :---: | :---: |
| Tổng số test thực thi (`executed`) | 76 | 76 |
| `PASS` / `FAIL` / `BLOCKED` | 66 / 10 / 0 | 76 / 0 / 0 |
| `pass_rate_%` | 86.8% | 100.0% |
| `req_covered` | 12/12 | 12/12 |
| `line_cov_%` | 100.0% | 100.0% |
| `branch_cov_%` | 100.0% | 100.0% |
| Mutation testing (`Killed`) | — | 8/8 (100%) |

### Các Defect đã phát hiện và khắc phục

1. **DEF-01 (`REQ-02`, ảnh hưởng thêm `REQ-10`):** `parked_hours` dùng `minutes // 60 + 1` khiến các mốc tròn giờ (60 phút, 120 phút, 300 phút...) bị cộng dư 1 giờ → Sửa thành `max(1, (minutes + 59) // 60)`.
2. **DEF-02 (`REQ-06`):** `ParkingLot.can_enter` dùng `self.debts.get(plate, 0) <= DEBT_LIMIT` thay vì `< DEBT_LIMIT`, cho phép xe nợ đúng `100.000đ` vẫn được vào → Sửa thành `< DEBT_LIMIT`.
3. **DEF-03 (`REQ-09`):** `ParkingLot.check_in` tăng `self.occupied += 1` trước khi kiểm tra `if plate in self.inside: raise ValueError("ALREADY_INSIDE")`, làm tăng sai số xe trong bãi khi từ chối → Đưa kiểm tra `ALREADY_INSIDE` lên trước `self.occupied += 1`.
4. **DEF-04 (`REQ-12`):** `ParkingLot.check_out` thực hiện `self.revenue += fee` trước khi cộng `LOST_TICKET` (`50.000đ`), khiến doanh thu bị thiếu tiền phạt mất vé → Cộng `LOST_TICKET` vào `fee` trước khi cộng dồn vào `self.revenue`.
# STLab03-EduParking

# BÁO CÁO BÀI TẬP STLab03 – UNIT TESTING & ASSERTIONS (EDUPARKING)

---

## 1. Thông tin sinh viên & Repository

| Mục | Thông tin |
| --- | --- |
| **Họ và tên** | Phạm Ngọc Hào |
| **MSSV** | 23110146 |
| **Học phần** | Software Testing |
| **Bài tập** | STLab03 – Unit Testing & Assertions (EduParking) |
| **GitHub URL** | https://github.com/phnghao |
| **File Notebook** | `23110146_PhamNgocHao_STLab03.ipynb` |
| **File Báo cáo** | `23110146_PhamNgocHao_STLab03_Report.md` |

---

## 2. Tổng quan EduParking & Phân tích 12 Requirement

### 2.1. Tổng quan ứng dụng EduParking

**EduParking** là ứng dụng quản lý bãi giữ xe trong bộ nhớ (in-memory) phục vụ bài thực hành kiểm thử đơn vị (Unit Testing) với `pytest`. Thời gian vào/ra (`datetime`) được truyền tường minh vào hàm để kết quả kiểm thử ổn định, lặp lại được ở mọi thời điểm chạy.

- **Hàm thuần (Stateless — `REQ-01` → `REQ-05`):**
  - `is_valid_plate(plate)`: kiểm tra định dạng biển số.
  - `parked_hours(time_in, time_out)`: tính số giờ gửi (làm tròn lên, tối thiểu 1 giờ).
  - `parking_fee(vehicle, hours)`: tính tiền gửi xe theo loại xe (`MOTORBIKE`, `CAR`), có gói đầu, giá giờ thêm và mức trần.
  - `occupancy_rate(occupied, capacity)`: tính phần trăm lấp đầy bãi.
- **Lớp có trạng thái (`ParkingLot` — `REQ-06` → `REQ-12`):**
  - State theo dõi: `occupied`, `inside`, `debts`, `blacklist`, `revenue`.
  - Phương thức: `can_enter(plate)`, `check_in(plate, vehicle, time_in)`, `check_out(plate, time_out, lost_ticket=False)`.
  - Thứ tự kiểm tra khi `check_in`: **đủ điều kiện vào (`NOT_ALLOWED`) → loại xe hợp lệ (`INVALID_VEHICLE`) → bãi còn chỗ (`LOT_FULL`) → xe chưa ở trong bãi (`ALREADY_INSIDE`)**.

### 2.2. Bảng phân tích 12 Requirement & Điểm chưa rõ (Ambiguity Log)

| REQ ID | Acceptance Criterion (từ đề bài) | Quy tắc suy diễn Expected độc lập | Điểm chưa rõ / Cần làm rõ với BA/PO |
| --- | --- | --- | --- |
| **REQ-01** | Biển số đúng dạng `NNL-NNNNN` (2 số, 1 chữ hoa, gạch nối, 5 số), ví dụ `59A-12345` | Chỉ gồm đúng 2 ký tự số ASCII `[0-9]`, 1 chữ cái hoa `[A-Z]`, dấu `-`, 5 chữ số `[0-9]`, không khoảng trắng hay xuống dòng thừa | Chưa nêu rõ cách xử lý khi truyền `None`/kiểu không phải `str`, hay biển số có khoảng trắng đầu/cuối hoặc chữ thường (xem Tình huống 3.2) |
| **REQ-02** | Giờ gửi làm tròn LÊN theo giờ, tối thiểu 1 giờ; đúng 60 phút tính 1 giờ; giờ ra trước giờ vào báo `INVALID_TIME` | `time_out < time_in` → `ValueError("INVALID_TIME")`; `0..60` phút → `1` giờ; `61..120` phút → `2` giờ (`max(1, ceil(minutes/60))`) | Chưa nêu rõ phần giây lẻ (ví dụ 60 phút 10 giây có tính 2 giờ hay làm tròn xuống phút) và chính sách miễn phí 15 phút đầu (xem 3.1) |
| **REQ-03** | `MOTORBIKE`: 5.000đ cho 4 giờ đầu, thêm 2.000đ/giờ, tối đa 30.000đ; số giờ < 1 báo `INVALID_HOURS` | `hours < 1` → `ValueError("INVALID_HOURS")`; `1..4h` → `5.000`; `hours > 4` → `min(5.000 + (hours - 4)*2.000, 30.000)` (chạm trần tại 17h) | Chưa nêu rõ mức trần 30.000đ áp dụng theo từng lượt gửi hay theo từng ngày khi gửi qua đêm nhiều ngày (xem 3.6) |
| **REQ-04** | `CAR`: 20.000đ cho 2 giờ đầu, thêm 10.000đ/giờ, tối đa 200.000đ; loại xe khác báo `INVALID_VEHICLE` (cả khi check-in) | `vehicle != "CAR"/"MOTORBIKE"` → `ValueError("INVALID_VEHICLE")`; `1..2h` → `20.000`; `hours > 2` → `min(20.000 + (hours - 2)*10.000, 200.000)` (chạm trần tại 20h) | Chưa nêu rõ chữ thường như `"car"` có chấp nhận không và mức trần 200.000đ theo lượt hay theo ngày |
| **REQ-05** | Tỉ lệ lấp đầy = số xe / sức chứa × 100; sức chứa ≤ 0 báo `INVALID_CAPACITY` | `capacity <= 0` → `ValueError("INVALID_CAPACITY")`; ngược lại trả `occupied / capacity * 100` | Chưa quy định xử lý khi `occupied < 0` hoặc `occupied > capacity`; chưa yêu cầu làm tròn cố định mấy chữ số thập phân |
| **REQ-06** | Được vào khi: biển số hợp lệ, không trong danh sách đen, nợ DƯỚI 100.000đ; ngược lại check-in báo `NOT_ALLOWED` | Đúng biển số AND `plate not in blacklist` AND `debt < 100.000` (tại đúng `100.000` phải bị từ chối `False` / `NOT_ALLOWED`) | Chưa nêu rõ cơ chế tăng/trả `debts` trong `ParkingLot` (được quản lý ngoài hay tự cộng khi thiếu tiền) |
| **REQ-07** | Check-in thành công: ghi nhận xe, số xe trong bãi tăng 1 | `inside[plate] = (vehicle, time_in)` và `occupied` tăng thêm `1` | Chưa nói rõ `ParkingLot.__init__` có kiểm tra `capacity <= 0` ngay lúc khởi tạo hay không |
| **REQ-08** | Bãi đầy báo `LOT_FULL`; dữ liệu không đổi | Khi `occupied >= capacity`, `check_in` ném `ValueError("LOT_FULL")` và toàn bộ `occupied`, `inside`, `debts`, `blacklist`, `revenue` giữ nguyên | Không có |
| **REQ-09** | Xe đang ở trong bãi check-in lại báo `ALREADY_INSIDE`; số xe không đổi | Khi `plate in inside` (và còn chỗ), `check_in` ném `ValueError("ALREADY_INSIDE")`, `occupied` và `inside` không đổi | Nếu bãi đồng thời đầy và xe đang ở trong bãi, thứ tự ưu tiên theo đề bài sẽ báo `LOT_FULL` trước `ALREADY_INSIDE` |
| **REQ-10** | Check-out: trả về phí, số xe giảm 1, xóa xe khỏi bãi, doanh thu CỘNG DỒN | Trả về `fee`, `occupied -= 1`, xóa `plate` khỏi `inside`, `revenue += fee` | Nếu `time_out < time_in` khi `check_out`, state phải giữ nguyên không bị trừ `occupied` hay xóa `inside` (xem 3.3) |
| **REQ-11** | Check-out xe không có trong bãi báo `NOT_INSIDE` | `plate not in inside` → `ValueError("NOT_INSIDE")`, mọi state giữ nguyên | Không có |
| **REQ-12** | Mất vé: cộng phụ thu 50.000đ vào phí VÀ vào doanh thu | `fee_final = fee_gui + 50.000`; cả giá trị trả về lẫn `revenue` cộng dồn đều phải bao gồm `50.000đ` này | Nếu phí gửi đã chạm trần (ví dụ 200.000đ), phụ thu 50.000đ vẫn cộng thêm thành 250.000đ (trần áp dụng cho phí gửi, không bao gồm tiền phạt mất vé) |

---

## 3. Bảng Test Data (Đủ 12 REQ — 76 Test Cases)

Mọi `Expected` dưới đây được tính hoàn toàn độc lập từ 12 requirement ở Mục 2.2 (không lấy từ output của code v1). Tổng cộng: **76 test cases** (`20 positive`, `25 negative`, `31 edge`).

| REQ | Loại | Test ID | Input | Expected | Suy ra từ requirement | Loại Assertion |
| --- | --- | --- | --- | --- | --- | --- |
| REQ-01 | positive | TC-001 | `plate="59A-12345"` | `True` | Đúng dạng `NNL-NNNNN` | Boolean (`assert result`) |
| REQ-01 | positive | TC-002 | `plate="29B-54321"` | `True` | Đúng dạng `NNL-NNNNN` | Boolean (`is True`) |
| REQ-01 | negative | TC-003 | `plate=""` | `False` | Chuỗi rỗng không khớp mẫu | Boolean (`assert not result`) |
| REQ-01 | negative | TC-004 | `plate="59a-12345"` | `False` | Chữ thường `a` không phải chữ hoa | Boolean (`assert not result`) |
| REQ-01 | negative | TC-005 | `plate="59A12345"` | `False` | Thiếu dấu gạch nối `-` | Boolean (`assert not result`) |
| REQ-01 | negative | TC-006 | `plate="59A-1234"` | `False` | Chỉ có 4 số cuối (cần 5 số) | Boolean (`assert not result`) |
| REQ-01 | negative | TC-007 | `plate="59A-123456"` | `False` | Dư 6 số cuối (cần 5 số) | Boolean (`assert not result`) |
| REQ-01 | negative | TC-008 | `plate="5A-12345"` | `False` | Chỉ có 1 số đầu (cần 2 số) | Boolean (`assert not result`) |
| REQ-01 | negative | TC-009 | `plate="59AB-12345"` | `False` | Có 2 chữ cái (chỉ cho 1 chữ hoa) | Boolean (`assert not result`) |
| REQ-01 | edge | TC-010 | `plate="00A-00000"` | `True` | Biên ký tự nhỏ nhất (`0`, `A`) | Boolean (`is expected`) |
| REQ-01 | edge | TC-011 | `plate="99Z-99999"` | `True` | Biên ký tự lớn nhất (`9`, `Z`) | Boolean (`is expected`) |
| REQ-01 | edge | TC-012 | `plate="59A-12345\n"` | `False` | Ký tự xuống dòng ở cuối chuỗi | Boolean (`is expected`) |
| REQ-02 | positive | TC-013 | `08:00 -> 08:30` (30p) | `1` | Làm tròn lên thành 1 giờ | Equality (`==`) |
| REQ-02 | positive | TC-014 | `08:00 -> 09:15` (75p) | `2` | 1h15p làm tròn lên thành 2 giờ | Equality (`==`) |
| REQ-02 | positive | TC-015 | `08:00 -> 11:45` (225p) | `4` | 3h45p làm tròn lên thành 4 giờ | Equality (`==`) |
| REQ-02 | negative | TC-016 | `08:00 -> 07:59` (-1p) | `ValueError("INVALID_TIME")` | Giờ ra trước giờ vào | Exception (`pytest.raises` + `match`) |
| REQ-02 | edge | TC-017 | `08:00 -> 08:00` (0p) | `1` | Tối thiểu 1 giờ | Equality (`==`) |
| REQ-02 | edge | TC-018 | `08:00 -> 08:01` (1p) | `1` | 1 phút làm tròn lên 1 giờ | Equality (`==`) |
| REQ-02 | edge | TC-019 | `08:00 -> 08:59` (59p) | `1` | 59 phút làm tròn lên 1 giờ | Equality (`==`) |
| REQ-02 | edge | TC-020 | `08:00 -> 09:00` (60p) | `1` | Đúng 60 phút tính 1 giờ | Equality (`==`) |
| REQ-02 | edge | TC-021 | `08:00 -> 09:01` (61p) | `2` | Vừa qua 60 phút lên 2 giờ | Equality (`==`) |
| REQ-02 | edge | TC-022 | `08:00 -> 10:00` (120p) | `2` | Đúng 120 phút tính 2 giờ | Equality (`==`) |
| REQ-03 | positive | TC-023 | `("MOTORBIKE", 2)` | `5_000` | Trong 4 giờ đầu: 5.000đ | Equality (`==`) |
| REQ-03 | positive | TC-024 | `("MOTORBIKE", 6)` | `9_000` | `5.000 + (6-4)*2.000 = 9.000đ` | Equality (`==`) |
| REQ-03 | positive | TC-025 | `("MOTORBIKE", 20)` | `30_000` | `5.000 + 16*2.000 = 37.000` → trần `30.000đ` | Equality (`==`) |
| REQ-03 | negative | TC-026 | `("MOTORBIKE", 0)` | `ValueError("INVALID_HOURS")` | Số giờ `< 1` báo `INVALID_HOURS` | Exception (`pytest.raises` + `match`) |
| REQ-03 | negative | TC-027 | `("MOTORBIKE", -1)` | `ValueError("INVALID_HOURS")` | Số giờ âm `< 1` báo `INVALID_HOURS` | Exception (`pytest.raises` + `match`) |
| REQ-03 | edge | TC-028 | `("MOTORBIKE", 1)` | `5_000` | Biên dưới tối thiểu 1 giờ | Equality (`==`) |
| REQ-03 | edge | TC-029 | `("MOTORBIKE", 4)` | `5_000` | Giờ cuối cùng của gói đầu | Equality (`==`) |
| REQ-03 | edge | TC-030 | `("MOTORBIKE", 5)` | `7_000` | Giờ đầu tiên tính thêm: `5.000 + 2.000` | Equality (`==`) |
| REQ-03 | edge | TC-031 | `("MOTORBIKE", 16)` | `29_000` | `5.000 + 12*2.000 = 29.000` (ngay dưới trần) | Equality (`==`) |
| REQ-03 | edge | TC-032 | `("MOTORBIKE", 17)` | `30_000` | `5.000 + 13*2.000 = 31.000` → chạm trần `30.000` | Equality (`==`) |
| REQ-04 | positive | TC-033 | `("CAR", 1)` | `20_000` | Trong 2 giờ đầu: 20.000đ | Equality (`==`) |
| REQ-04 | positive | TC-034 | `("CAR", 5)` | `50_000` | `20.000 + (5-2)*10.000 = 50.000đ` | Equality (`==`) |
| REQ-04 | positive | TC-035 | `("CAR", 25)` | `200_000` | Vượt trần → tối đa `200.000đ` | Equality (`==`) |
| REQ-04 | negative | TC-036 | `("TRUCK", 2)` | `ValueError("INVALID_VEHICLE")` | Loại xe không hợp lệ | Exception (`pytest.raises` + `match`) |
| REQ-04 | negative | TC-037 | `("BICYCLE", 2)` | `ValueError("INVALID_VEHICLE")` | Loại xe không hợp lệ | Exception (`pytest.raises` + `match`) |
| REQ-04 | negative | TC-038 | `("", 2)` | `ValueError("INVALID_VEHICLE")` | Chuỗi loại xe rỗng | Exception (`pytest.raises` + `match`) |
| REQ-04 | edge | TC-039 | `("CAR", 2)` | `20_000` | Giờ cuối gói đầu CAR | Equality (`==`) |
| REQ-04 | edge | TC-040 | `("CAR", 3)` | `30_000` | Giờ đầu tính thêm: `20.000 + 10.000` | Equality (`==`) |
| REQ-04 | edge | TC-041 | `("CAR", 19)` | `190_000` | `20.000 + 17*10.000 = 190.000` (ngay dưới trần) | Equality (`==`) |
| REQ-04 | edge | TC-042 | `("CAR", 20)` | `200_000` | `20.000 + 18*10.000 = 200.000` (chạm trần) | Equality (`==`) |
| REQ-04 | edge | TC-043 | `("CAR", 21)` | `200_000` | Ngay trên điểm chạm trần → `200.000` | Equality (`==`) |
| REQ-05 | positive | TC-044 | `occupied=5, capacity=10` | `50.0` | `5 / 10 * 100 = 50.0` | Equality (`==`) |
| REQ-05 | positive | TC-045 | `occupied=1, capacity=3` | `33.3333` (±1e-4) | `1 / 3 * 100 = 33.3333...` | Float (`pytest.approx(..., abs=1e-4)`) |
| REQ-05 | negative | TC-046 | `occupied=1, capacity=0` | `ValueError("INVALID_CAPACITY")` | `capacity <= 0` | Exception (`pytest.raises` + `match`) |
| REQ-05 | negative | TC-047 | `occupied=1, capacity=-5` | `ValueError("INVALID_CAPACITY")` | `capacity < 0` | Exception (`pytest.raises` + `match`) |
| REQ-05 | edge | TC-048 | `occupied=0, capacity=10` | `0.0` | Bãi trống hoàn toàn (`0%`) | Equality (`==`) |
| REQ-05 | edge | TC-049 | `occupied=10, capacity=10` | `100.0` | Bãi đầy hoàn toàn (`100%`) | Equality (`==`) |
| REQ-06 | positive | TC-050 | `plate="59A-12345"`, sạch nợ, không blacklist | `True` | Thỏa cả 3 điều kiện vào | Boolean (`is True`) |
| REQ-06 | negative | TC-051 | `plate="59A-12345"` trong `blacklist` → `check_in` | `NOT_ALLOWED`, state không đổi | Có trong `blacklist` → từ chối & giữ state | Exception + Equality (state) |
| REQ-06 | negative | TC-052 | `plate="59a-12345"` sai định dạng → `check_in` | `NOT_ALLOWED`, state không đổi | Biển số sai → `NOT_ALLOWED` & giữ state | Exception + Equality (state) |
| REQ-06 | negative | TC-053 | `plate="59A-12345"`, `vehicle="TRUCK"` → `check_in` | `INVALID_VEHICLE`, state không đổi | Đủ điều kiện vào nhưng xe sai (REQ-04) | Exception + Equality (state) |
| REQ-06 | edge | TC-054 | `debts["59A-12345"] = 99_999` → `can_enter` | `True` | Nợ `< 100.000` (dưới biên 1đ) | Boolean (`is expected`) |
| REQ-06 | edge | TC-055 | `debts["59A-12345"] = 100_000` → `can_enter` | `False` | Phải DƯỚI `100.000đ` → đúng `100.000` bị từ chối | Boolean (`is expected`) |
| REQ-06 | edge | TC-056 | `debts["59A-12345"] = 100_001` → `can_enter` | `False` | Trên biên `100.000đ` → từ chối | Boolean (`is expected`) |
| REQ-06 | edge | TC-057 | `debts["59A-12345"] = 100_000` → `check_in` | `NOT_ALLOWED`, state không đổi | Kiểm tra qua `check_in` tại đúng biên nợ | Exception + Equality (state) |
| REQ-07 | positive | TC-058 | `check_in("59A-12345", "MOTORBIKE", IN_TIME)` | `occupied=1`, `inside` ghi nhận xe | Ghi nhận xe và `occupied += 1` | Equality (`==`) |
| REQ-07 | positive | TC-059 | Check-in liên tiếp 2 xe khác biển số | `occupied=2`, cả 2 có trong `inside` | Mỗi xe hợp lệ tăng 1 và lưu đúng thông tin | Equality (`==`) |
| REQ-07 | edge | TC-060 | Check-in lấp chỗ cuối cùng (`capacity=2`) | `occupied == capacity`, xe nằm trong `inside` | Cho phép nhận đến đúng sức chứa | Equality + Boolean (`in`) |
| REQ-08 | negative | TC-061 | Bãi đầy (`2/2`), check-in xe thứ 3 | `ValueError("LOT_FULL")` | `occupied >= capacity` → `LOT_FULL` | Exception (`pytest.raises` + `match`) |
| REQ-08 | negative | TC-062 | Bãi đầy (`2/2`), check-in xe thứ 3 | `LOT_FULL`, toàn bộ state giữ nguyên | Dữ liệu (`occupied`, `inside`, `debts`, `blacklist`, `revenue`) không đổi | Exception + Equality (state) |
| REQ-08 | edge | TC-063 | `ParkingLot(1)` nhận 1 xe, check-in xe thứ 2 | `LOT_FULL`, `occupied=1`, `inside` chỉ có xe 1 | Bãi sức chứa tối thiểu `1` đầy ngay sau 1 lượt | Exception + Equality (state) |
| REQ-09 | negative | TC-064 | Xe `"59A-12345"` đã vào, check-in lại | `ValueError("ALREADY_INSIDE")` | Xe đang ở trong bãi → `ALREADY_INSIDE` | Exception (`pytest.raises` + `match`) |
| REQ-09 | negative | TC-065 | Xe `"59A-12345"` đã vào, check-in lại | `ALREADY_INSIDE`, `occupied=1`, state không đổi | Từ chối trùng xe và `occupied` không tăng | Exception + Equality (state) |
| REQ-09 | edge | TC-066 | Check-in → Check-out → Check-in lại cùng biển số | `occupied=1`, `inside` cập nhật giờ vào mới | Sau khi ra khỏi bãi, xe được phép vào lại | Equality (`==`) |
| REQ-10 | positive | TC-067 | Check-out `"59A-12345"` sau 2h30p | `fee=5_000`, `occupied=0`, `inside={}`, `revenue=5_000` | Trả phí 3h xe máy (5.000đ), xóa xe, giảm `occupied`, cộng doanh thu | Equality (`==`) |
| REQ-10 | positive | TC-068 | Check-out 2 xe liên tiếp (xe máy 5h, ô tô 3h) | `fee1=7_000`, `fee2=30_000`, `revenue=37_000`, `occupied=0` | Doanh thu cộng dồn `7.000 + 30.000 = 37.000đ` | Equality (`==`) |
| REQ-10 | negative | TC-069 | Check-out với `time_out = 07:30 < 08:00` | `INVALID_TIME`, `occupied=1`, xe còn trong `inside`, `revenue=0` | Giờ ra sai ném lỗi và không làm hỏng state | Exception + Equality (state) |
| REQ-10 | edge | TC-070 | Check-out `"CAR"` sau đúng 120 phút (`08:00->10:00`) | `fee=20_000`, `revenue=20_000`, `occupied=1` | Đúng 120 phút tính 2 giờ → 20.000đ (không bị vọt lên 3h = 30.000đ) | Equality (`==`) |
| REQ-11 | negative | TC-071 | Check-out biển số không có trong bãi (đã có xe khác bên trong) | `NOT_INSIDE`, `occupied=1`, `inside` giữ nguyên, `revenue=0` | Xe không ở trong bãi → `NOT_INSIDE` và state giữ nguyên | Exception + Equality (state) |
| REQ-11 | negative | TC-072 | Check-out lần 2 cùng 1 xe đã check-out | `NOT_INSIDE`, `occupied=0`, `inside={}`, `revenue=5_000` | Xe đã ra không được check-out lại | Exception + Equality (state) |
| REQ-11 | edge | TC-073 | Check-out trên bãi trống hoàn toàn | `NOT_INSIDE`, `occupied=0`, `revenue=0` | Biên bãi rỗng không có xe nào | Exception + Equality (state) |
| REQ-12 | positive | TC-074 | Xe máy 1h30p, `lost_ticket=True` | `fee=55_000`, `revenue=55_000`, `occupied=0`, `inside={}` | `5.000 + 50.000 = 55.000đ` vào cả phí trả về và `revenue` | Equality (`==`) |
| REQ-12 | positive | TC-075 | Đã có `revenue=20_000`, xe máy 30p `lost_ticket=True` | `fee=55_000`, `revenue=75_000`, `occupied=0` | Cộng dồn `20.000 + 55.000 = 75.000đ` | Equality (`==`) |
| REQ-12 | edge | TC-076 | Ô tô gửi 25h (chạm trần 200.000đ) + `lost_ticket=True` | `fee=250_000`, `revenue=250_000`, `occupied=0`, `inside={}` | Mức trần 200.000đ áp dụng cho phí gửi, cộng thêm 50.000đ mất vé | Equality (`==`) |

---

## 4. Giải thích Code Test & Minh chứng (E01 – E06) + Câu hỏi Code (Mục 2.2)

### 4.1. Minh chứng E01 – E06 (Cấu trúc, AAA, Assertions, Isolation, Parametrize)

- **E01 — Cấu trúc source và notebook đã chạy:**
  Thư mục dự án gồm `parking_app_v1.py`, `parking_app.py` (v2), `test_parking_functions.py` (49 tests cho REQ-01 → REQ-05), `test_parking_lot.py` (27 tests cho REQ-06 → REQ-12), `test_report.py` (giữ nguyên chuẩn từ Instruction), thư mục `reports/v1` và `reports/v2`, cùng notebook `23110146_PhamNgocHao_STLab03.ipynb` đã thực thi toàn bộ các cell từ Bước 1 đến Bước 8 và lưu đầy đủ output.
- **E02 — Bảng test data của 12 REQ:**
  Đã thiết kế đầy đủ ở **Mục 3** với 76 test cases (mỗi REQ ≥ 3 test, tổng 20 positive, 25 negative, 31 edge), mọi expected được suy ra trực tiếp từ acceptance criteria.
- **E03 — Code AAA (Arrange – Act – Assert):**
  Ví dụ trích từ `test_parking_lot.py` (`TestReq10CheckOut.test_positive_check_out_returns_fee_and_updates_state`):
  ```python
  def test_positive_check_out_returns_fee_and_updates_state(self):
      time_out = OUT_TIME                                   # Arrange: chuẩn bị giờ ra (2h30p -> 3h)
      fee = self.lot.check_out("59A-12345", time_out)       # Act: gọi đúng 1 hành động check_out
      assert fee == 5_000                                   # Assert: kiểm tra cả giá trị trả về và state
      assert self.lot.occupied == 0
      assert self.lot.inside == {}
      assert self.lot.revenue == 5_000
  ```
- **E04 — Code đủ 4 loại assertion:**
  1. **Equality (`==`):** `assert fee == 5_000` (`test_parking_lot.py`).
  2. **Boolean (`assert x`, `assert not x`, `is True/False`):** `assert result`, `assert not result`, `assert allowed is expected` (`test_parking_functions.py`, `test_parking_lot.py`).
  3. **Float approximation (`pytest.approx`):** `assert rate == pytest.approx(33.3333, abs=1e-4)` trong `TestReq05OccupancyRate.test_positive_repeating_decimal_uses_approx`.
  4. **Exception có `match` (`pytest.raises(..., match=...)`):** Bao phủ đầy đủ 8 mã lỗi nghiệp vụ: `INVALID_TIME`, `INVALID_HOURS`, `INVALID_VEHICLE`, `INVALID_CAPACITY`, `NOT_ALLOWED`, `LOT_FULL`, `ALREADY_INSIDE`, `NOT_INSIDE`.
- **E05 — Code `setup_method` và giải thích isolation:**
  ```python
  class ParkingLotCase:
      """Setup/Teardown dùng chung: mỗi test nhận một bãi xe mới sức chứa 2."""

      def setup_method(self):
          self.lot = ParkingLot(2)

      def teardown_method(self):
          self.lot.inside.clear()
          self.lot.debts.clear()
          self.lot.blacklist.clear()
  ```
  Tất cả 7 lớp test từ `TestReq06...` đến `TestReq12...` đều kế thừa `ParkingLotCase`. Trước **mỗi** hàm test (kể cả từng bộ dữ liệu trong `@pytest.mark.parametrize`), `pytest` tạo lại `self.lot = ParkingLot(2)` mới tinh và sau mỗi hàm test chạy `teardown_method` dọn state, bảo đảm **Test Isolation** tuyệt đối: một test làm đầy bãi hay thêm nợ/blacklist không bao giờ ảnh hưởng đến các test chạy sau, dù đổi thứ tự chạy.
- **E06 — Code `@pytest.mark.parametrize` và output tương ứng:**
  Bộ test sử dụng `@pytest.mark.parametrize` ở **14 hàm test** (13 hàm ở `test_parking_functions.py`, 1 hàm ở `test_parking_lot.py`). Ví dụ `TestReq03MotorbikeFee.test_edge_motorbike_boundaries`:
  ```python
  @pytest.mark.parametrize("hours, expected", [
      (1, 5_000), (4, 5_000), (5, 7_000), (16, 29_000), (17, 30_000),
  ])
  def test_edge_motorbike_boundaries(self, hours, expected):
      vehicle = "MOTORBIKE"                  # Arrange
      fee = parking_fee(vehicle, hours)      # Act
      assert fee == expected                 # Assert
  ```
  Khi chạy `pytest -v`, pytest tách thành 5 test case độc lập (`[1-5000]`, `[4-5000]`, `[5-7000]`, `[16-29000]`, `[17-30000]`), một case FAIL không làm ngừng 4 case còn lại.

### 4.2. Trả lời 5 câu hỏi giải thích code (Mục 2.2)

1. **Giải thích vì sao các giá trị `4, 5, 16, 17` giờ trong REQ-03 là edge case:**
   - Theo REQ-03 (`MOTORBIKE`: 5.000đ cho 4 giờ đầu, thêm 2.000đ/giờ, tối đa 30.000đ):
     - **`4` giờ và `5` giờ** là biên chuyển bậc giá giữa gói đầu và giờ tính thêm: tại `4h` vẫn ở gói đầu (`5.000đ`, `max(0, 4-4) = 0`), sang `5h` bắt đầu tính thêm 1 giờ (`5.000 + 2.000 = 7.000đ`).
     - **`16` giờ và `17` giờ** là biên chạm mức trần `30.000đ`: tại `16h` phí là `5.000 + 12 × 2.000 = 29.000đ` (ngay dưới trần), còn tại `17h` công thức tuyến tính ra `5.000 + 13 × 2.000 = 31.000đ > 30.000đ` nên bị kẹp về đúng trần `30.000đ`.
2. **Giải thích vì sao REQ-09 cần hai test riêng: một cho ngoại lệ, một cho `occupied`:**
   - Khi ném ngoại lệ `ValueError("ALREADY_INSIDE")` trong một hàm chỉ kiểm tra `pytest.raises`, test vẫn **PASS** ngay cả khi code trước lệnh `raise` đã làm sai lệch state (như lỗi trong v1 tăng `self.occupied += 1` trước khi kiểm tra `plate in self.inside`).
   - Tách 2 test riêng (`test_negative_already_inside_raises` và `test_negative_already_inside_keeps_occupied_and_state_unchanged`) giúp cô lập rõ hai trách nhiệm: một test xác nhận hợp đồng báo lỗi đúng mã `ALREADY_INSIDE`, test kia xác nhận tính toàn vẹn dữ liệu (`occupied == 1`, `inside` không đổi) khi thao tác bị từ chối — giúp chẩn đoán nguyên nhân FAIL ngay lập tức.
3. **`setup_method` trong bài của em chạy bao nhiêu lần? Chứng minh bằng output:**
   - Trong `test_parking_lot.py`, có tổng cộng **27 test case** thuộc 7 lớp con kế thừa `ParkingLotCase`. Riêng `TestReq10CheckOut` (4 test case) ghi đè `setup_method` và gọi `super().setup_method()`.
   - Do đó, `ParkingLotCase.setup_method` chạy đúng **27 lần** (và `TestReq10CheckOut.setup_method` chạy thêm **4 lần** cho 4 test của REQ-10).
   - Bằng chứng thực tế từ lệnh `pytest -p no:cacheprovider --setup-show test_parking_lot.py`: đếm được đúng **27 dòng** `SETUP F _xunit_setup_method_fixture_...` tương ứng với 27 test items.
4. **Hàm `read_results` phân biệt `FAIL` và `BLOCKED` thế nào? Khi nào bài của em có `BLOCKED`?**
   - Trong `test_report.py`:
     ```python
     bad = case.find("failure")
     err = case.find("error")
     skip = case.find("skipped")
     status = "FAIL" if bad is not None else "BLOCKED" if err is not None or skip is not None else "PASS"
     ```
   - `FAIL` khi trong `junit.xml` thẻ `<testcase>` chứa `<failure>` (tức `assert` sai hoặc `pytest.raises` không nhận được lỗi).
   - `BLOCKED` khi `<testcase>` chứa `<error>` (lỗi xảy ra trong `setup_method` / `teardown_method` / fixture trước hoặc sau thân test) hoặc `<skipped>` (test bị đánh dấu `@pytest.mark.skip` / `skipif` / `pytest.skip()`).
   - Bài của em hiện có `BLOCKED = 0`. Sẽ xuất hiện `BLOCKED` nếu có lỗi runtime trong `setup_method`/`teardown_method` (ví dụ `ParkingLotCase.setup_method` ném exception) hoặc có test bị skip.
5. **Công thức tính `pass_rate_%` và `req_covered` trong `Summary`:**
   - `pass_rate_% = round(100 * n["PASS"] / len(df), 1)` (tỉ lệ % số test `PASS` trên tổng số test thực thi `executed`, làm tròn 1 chữ số thập phân).
     - Với v1: `round(100 * 66 / 76, 1) = 86.8`.
     - Với v2: `round(100 * 76 / 76, 1) = 100.0`.
   - `req_covered = f"{df['requirement'].isin(requirements).groupby(df['requirement']).any().sum()}/{len(requirements)}"` — đếm số lượng mã `requirement` khác nhau xuất hiện trong `df` mà nằm trong từ điển `REQUIREMENTS` (`12` REQ), chia cho tổng số requirement (`12`), kết quả ở cả v1 và v2 đều là `12/12`.

---

## 5. Test Report Lần 1 (`reports/v1`) & Phân tích FAIL (E07 – E09)

### 5.1. Minh chứng E07 & E08 — Kết quả chạy trên EduParking v1

- **Lệnh thực thi:** `build_report("EduParking v1", "parking_app", ["test_parking_functions.py", "test_parking_lot.py"], REQUIREMENTS, "reports/v1")`
- **Summary v1:**

| executed | pass | fail | blocked | pass_rate_% | req_covered | line_cov_% | branch_cov_% |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 76 | 66 | 10 | 0 | 86.8 | 12/12 | 100.0 | 100.0 |

- **Traceability v1 (Không có dòng `UNMAPPED`):**

| Requirement | PASS | FAIL | BLOCKED | Result |
| --- | :---: | :---: | :---: | :---: |
| REQ-01 | 12 | 0 | 0 | PASS |
| REQ-02 | 8 | 2 | 0 | FAIL |
| REQ-03 | 10 | 0 | 0 | PASS |
| REQ-04 | 11 | 0 | 0 | PASS |
| REQ-05 | 6 | 0 | 0 | PASS |
| REQ-06 | 6 | 2 | 0 | FAIL |
| REQ-07 | 3 | 0 | 0 | PASS |
| REQ-08 | 3 | 0 | 0 | PASS |
| REQ-09 | 2 | 1 | 0 | FAIL |
| REQ-10 | 2 | 2 | 0 | FAIL |
| REQ-11 | 3 | 0 | 0 | PASS |
| REQ-12 | 0 | 3 | 0 | FAIL |

- **File sinh ra trong `reports/v1/`:** `test_report.xlsx` (4 sheet: `Summary`, `Traceability`, `Execution`, `Failures`), `dashboard.html`, `pytest_report.html`, `test_execution.csv`, `junit.xml`, `coverage.json`, `pytest_log.txt`, `chart.png`. *(Xem trực tiếp biểu đồ trong `reports/v1/chart.png` và notebook).*

### 5.2. Minh chứng E09 — Chi tiết 10 test FAIL ở v1 & Mã nguồn nghi vấn

| Test ID | REQ | Tên test | Expected vs Actual | Nguyên nhân quy về Defect |
| --- | --- | --- | --- | --- |
| `TC-020` | REQ-02 | `test_edge_exact_minute_boundaries[time_out3-1]` | Expected `1`, Actual `2` | **DEF-01** (`parked_hours`: `minutes // 60 + 1` tại 60p) |
| `TC-022` | REQ-02 | `test_edge_exact_minute_boundaries[time_out5-2]` | Expected `2`, Actual `3` | **DEF-01** (`parked_hours`: `minutes // 60 + 1` tại 120p) |
| `TC-055` | REQ-06 | `test_edge_debt_around_limit[100000-False]` | Expected `False`, Actual `True` | **DEF-02** (`can_enter`: `<= DEBT_LIMIT`) |
| `TC-057` | REQ-06 | `test_edge_debt_at_limit_check_in_raises_and_keeps_state` | Expected `ValueError("NOT_ALLOWED")`, Actual không ném lỗi | **DEF-02** (`can_enter`: `<= DEBT_LIMIT`) |
| `TC-065` | REQ-09 | `test_negative_already_inside_keeps_occupied_and_state_unchanged` | Expected `occupied == 1`, Actual `occupied == 2` | **DEF-03** (`check_in`: tăng `occupied` trước khi check `ALREADY_INSIDE`) |
| `TC-068` | REQ-10 | `test_positive_revenue_accumulates_across_check_outs` | Expected `fee1 == 7_000`, Actual `fee1 == 9_000` | **DEF-01** (hệ quả: `08:00->13:00` đúng 300p bị tính thành 6h) |
| `TC-070` | REQ-10 | `test_edge_car_exact_120_minutes_charges_two_hours` | Expected `20_000`, Actual `30_000` | **DEF-01** (hệ quả: 120p bị tính thành 3h) |
| `TC-074` | REQ-12 | `test_positive_lost_ticket_adds_surcharge_to_fee_and_revenue` | Expected `revenue == 55_000`, Actual `5_000` | **DEF-04** (`check_out`: cộng `revenue` trước khi cộng `LOST_TICKET`) |
| `TC-075` | REQ-12 | `test_positive_lost_ticket_accumulates_with_previous_revenue` | Expected `revenue == 75_000`, Actual `25_000` | **DEF-04** (`check_out`: thiếu `50.000đ` mất vé trong `revenue`) |
| `TC-076` | REQ-12 | `test_edge_lost_ticket_with_capped_car_fee` | Expected `revenue == 250_000`, Actual `200_000` | **DEF-04** (`check_out`: thiếu `50.000đ` mất vé trong `revenue`) |

---

## 6. Defect Report (4 Defect trong EduParking v1)

### DEF-01 — Tính dư 1 giờ khi thời gian gửi chia hết cho 60 phút
- **Defect ID / Title:** `DEF-01` — `parked_hours` làm tròn sai ở mốc tròn giờ (60, 120, 300 phút...)
- **Trace:** `REQ-02` (và ảnh hưởng dây chuyền tới `REQ-10`); `TC-020` (`test_edge_exact_minute_boundaries[time_out3-1]`), `TC-022`, `TC-068`, `TC-070`.
- **Reproduce:** Gọi `parked_hours(datetime(2026, 3, 1, 8, 0), datetime(2026, 3, 1, 9, 0))` (chênh lệch đúng `60` phút) hoặc `check_out` ô tô gửi đúng `120` phút.
- **Expected vs Actual:** Expected trả về `1` giờ (và phí CAR 2h là `20.000đ`); Actual trả về `2` giờ (và phí CAR bị tính thành `30.000đ`).
- **Root cause:** Hàm `parked_hours` (`parking_app_v1.py`, dòng `return minutes // 60 + 1`) luôn cộng `1` kể cả khi `minutes % 60 == 0`, vi phạm REQ-02 ("đúng 60 phút tính 1 giờ").
- **Severity / Priority:** **Major / High** — Mọi lượt gửi tròn giờ (1h, 2h, 3h...) đều bị tính lố 1 giờ và thu dư tiền khách hàng.
- **Fix & Regression:** Sửa thành `return max(1, (minutes + 59) // 60)`. Chạy lại toàn bộ 76 test (đặc biệt `TestReq02ParkedHours` và `TestReq10CheckOut`).

### DEF-02 — Cho phép xe nợ đúng 100.000đ được vào bãi
- **Defect ID / Title:** `DEF-02` — Sai toán tử so sánh tại biên giới hạn nợ `DEBT_LIMIT = 100_000`
- **Trace:** `REQ-06`; `TC-055` (`test_edge_debt_around_limit[100000-False]`), `TC-057` (`test_edge_debt_at_limit_check_in_raises_and_keeps_state`).
- **Reproduce:** Tạo `lot = ParkingLot(2)`, gán `lot.debts["59A-12345"] = 100_000`, gọi `lot.can_enter("59A-12345")` hoặc `lot.check_in("59A-12345", "CAR", IN_TIME)`.
- **Expected vs Actual:** Expected `can_enter` trả `False` và `check_in` ném `ValueError("NOT_ALLOWED")`, `occupied == 0`, `inside == {}`; Actual `can_enter` trả `True`, `check_in` thành công (`occupied == 1`, `inside` ghi nhận xe).
- **Root cause:** Phương thức `ParkingLot.can_enter` (`parking_app_v1.py`) viết `self.debts.get(plate, 0) <= DEBT_LIMIT` thay vì `< DEBT_LIMIT`, vi phạm REQ-06 ("nợ DƯỚI 100.000đ").
- **Severity / Priority:** **Major / High** — Cho phép xe vượt ngưỡng nợ được tiếp tục gửi xe, vi phạm chính sách công nợ.
- **Fix & Regression:** Sửa `<= DEBT_LIMIT` thành `< DEBT_LIMIT`. Chạy lại toàn bộ 76 test (đặc biệt `TestReq06CanEnterAndNotAllowed`).

### DEF-03 — `check_in` tăng `occupied` trước khi kiểm tra xe đã ở trong bãi
- **Defect ID / Title:** `DEF-03` — Sai thứ tự cập nhật state trong `check_in` làm hỏng `occupied` khi báo `ALREADY_INSIDE`
- **Trace:** `REQ-09`; `TC-065` (`test_negative_already_inside_keeps_occupied_and_state_unchanged`).
- **Reproduce:** Tạo `lot = ParkingLot(2)`, gọi `lot.check_in("59A-12345", "MOTORBIKE", IN_TIME)`, sau đó gọi lại `lot.check_in("59A-12345", "CAR", OUT_TIME)`.
- **Expected vs Actual:** Expected ném `ValueError("ALREADY_INSIDE")` và `lot.occupied == 1`; Actual ném đúng `ValueError("ALREADY_INSIDE")` nhưng `lot.occupied == 2` (làm bãi đầy giả, từ chối xe khác).
- **Root cause:** Trong `ParkingLot.check_in`, dòng `self.occupied += 1` đặt TRƯỚC khối `if plate in self.inside: raise ValueError("ALREADY_INSIDE")`.
- **Severity / Priority:** **Critical / Urgent** — Tham nhũng trạng thái bãi xe (`occupied` lệch vĩnh viễn so với số lượng thực tế trong `inside`), gây lỗi dây chuyền `LOT_FULL` giả.
- **Fix & Regression:** Đưa `if plate in self.inside: raise ValueError("ALREADY_INSIDE")` lên trước `self.occupied += 1`. Chạy lại toàn bộ 76 test (đặc biệt `TestReq07`, `TestReq08`, `TestReq09`).

### DEF-04 — Doanh thu thiếu phụ thu 50.000đ khi mất vé
- **Defect ID / Title:** `DEF-04` — `check_out` cộng `revenue` trước khi cộng `LOST_TICKET`
- **Trace:** `REQ-12`; `TC-074`, `TC-075`, `TC-076`.
- **Reproduce:** Check-in `"59A-12345"` (`MOTORBIKE`, `08:00`), gọi `lot.check_out("59A-12345", datetime(2026, 3, 1, 9, 30), lost_ticket=True)`.
- **Expected vs Actual:** Expected trả về `55_000` và `lot.revenue == 55_000`; Actual trả về `55_000` nhưng `lot.revenue == 5_000` (mất 50.000đ khỏi doanh thu).
- **Root cause:** Trong `ParkingLot.check_out`, dòng `self.revenue += fee` thực hiện TRƯỚC khối `if lost_ticket: fee += LOST_TICKET`, vi phạm REQ-12 ("cộng phụ thu 50.000đ vào phí VÀ vào doanh thu").
- **Severity / Priority:** **Critical / Urgent** — Thất thoát tài chính nghiêm trọng, số tiền thu từ khách không khớp sổ doanh thu hệ thống.
- **Fix & Regression:** Đưa khối `if lost_ticket: fee += LOST_TICKET` lên trước `self.revenue += fee`. Chạy lại toàn bộ 76 test (đặc biệt `TestReq10CheckOut` và `TestReq12LostTicket`).

---

## 7. Bản sửa v2, Test Report v2 & So sánh v1–v2 (E10, E12)

### 7.1. Các dòng sửa trong `parking_app.py` (v2)

Bản gốc được sao lưu nguyên vẹn tại `parking_app_v1.py`. Bốn điểm sửa trên `parking_app.py`:
1. `parked_hours`: `return minutes // 60 + 1` → `return max(1, (minutes + 59) // 60)`
2. `ParkingLot.can_enter`: `<= DEBT_LIMIT` → `< DEBT_LIMIT`
3. `ParkingLot.check_in`: kiểm tra `if plate in self.inside: raise ValueError("ALREADY_INSIDE")` trước khi `self.occupied += 1`
4. `ParkingLot.check_out`: cộng `if lost_ticket: fee += LOST_TICKET` trước khi `self.revenue += fee`

### 7.2. Bảng so sánh `reports/v1` vs `reports/v2` (E10)

Không có bất kỳ test case hay expected nào bị sửa khi chuyển sang chạy regression trên v2.

| Chỉ số | EduParking v1 | EduParking v2 | Chênh lệch |
| --- | :---: | :---: | :---: |
| `executed` | 76 | 76 | 0 |
| `pass` | 66 | 76 | +10 |
| `fail` | 10 | 0 | -10 |
| `blocked` | 0 | 0 | 0 |
| `pass_rate_%` | 86.8% | 100.0% | +13.2% |
| `req_covered` | 12/12 | 12/12 | 0 |
| `line_cov_%` | 100.0% | 100.0% | 0.0% |
| `branch_cov_%` | 100.0% | 100.0% | 0.0% |

Tất cả 12/12 requirement trong `reports/v2/test_report.xlsx` (sheet `Traceability`) đều đạt trạng thái `PASS`, biểu đồ `reports/v2/chart.png` toàn màu xanh, sheet `Failures` rỗng.

### 7.3. Minh chứng GitHub Repository & README (E12)

Repository chứa đầy đủ mã nguồn (`parking_app_v1.py`, `parking_app.py`), bộ test (`test_parking_functions.py`, `test_parking_lot.py`), script report (`test_report.py`), hai bộ báo cáo (`reports/v1`, `reports/v2`), notebook đã chạy (`23110146_PhamNgocHao_STLab03.ipynb`), `requirements.txt`, và `README.md` hướng dẫn chạy lại từ môi trường sạch.

---

## 8. Đánh giá Chất Lượng Bộ Test: Coverage & Mutation Testing (E11)

### 8.1. Coverage trên `parking_app.py` (v2)

Chạy `pytest --cov=parking_app --cov-branch --cov-report=term-missing`:
- **Statements:** `56/56` (`Miss = 0`, **Line coverage = 100.0%**)
- **Branches:** `20/20` (`BrPart = 0`, **Branch coverage = 100.0%**)

Tuy nhiên, ở v1 coverage cũng đã đạt `100.0%` line và `100.0%` branch mà vẫn lọt 4 lỗi — chứng minh coverage chỉ đo "code đã được thực thi", không đo "expected có đúng không". Vì vậy cần thêm Mutation Testing.

### 8.2. Kết quả Mutation Testing (8 Mutant trên v2 — Minh chứng E11)

Mỗi mutant được chạy trên thư mục tạm cô lập (`tempfile.TemporaryDirectory`) cùng bộ 76 test:

| Mutant | Mô tả thay đổi trên `parking_app.py` v2 | Killed | Kết quả pytest |
| --- | --- | :---: | --- |
| **M1** | `return max(1, (minutes + 59) // 60)` → `return max(1, minutes // 60)` (làm tròn xuống) | `True` | `3 failed, 73 passed` |
| **M2** | `return min(fee, cap)` → `return fee` (bỏ mức trần phí gửi xe) | `True` | `5 failed, 71 passed` |
| **M3** | `* extra` → `* (extra + 1_000)` (sai đơn giá giờ thêm) | `True` | `7 failed, 69 passed` |
| **M4** | `< DEBT_LIMIT` → `<= DEBT_LIMIT` (cho phép nợ đúng 100.000đ) | `True` | `2 failed, 74 passed` |
| **M5** | `self.occupied >= self.capacity` → `self.occupied > self.capacity` (bãi đầy cho dư 1 xe) | `True` | `3 failed, 73 passed` |
| **M6** | `self.revenue += fee` → `self.revenue = fee` (ghi đè doanh thu thay vì cộng dồn) | `True` | `2 failed, 74 passed` |
| **M7** | `self.occupied -= 1` → `self.occupied -= 2` (trừ sai số xe khi check-out) | `True` | `8 failed, 68 passed` |
| **M8** | `fee += LOST_TICKET` → `fee += 0` (bỏ cộng phụ thu mất vé) | `True` | `3 failed, 73 passed` |

- **Nhận xét:** **8/8 mutant đều bị tiêu diệt (`100%` mutation score)**, chứng tỏ các assertion kiểm tra giá trị trả về, biên, ngoại lệ và state (`occupied`, `inside`, `revenue`) của bộ test đủ chặt để phát hiện sai lệch logic ở cả hàm thuần lẫn `ParkingLot`.
- **Ví dụ Mutant tương đương (Equivalent Mutant) trong EduParking:**
  Nếu trong `parked_hours` đổi `return max(1, (minutes + 59) // 60)` thành `return 1 if minutes == 0 else (minutes + 59) // 60`, thì với mọi `minutes >= 0` hai biểu thức cho cùng một kết quả toán học (`minutes = 0` → `1`; `minutes >= 1` → `(minutes + 59) // 60 >= 1`). Không tồn tại test nào phân biệt được mutant này vì hành vi đầu vào/đầu ra hoàn toàn tương đương.

---

## 9. Phần 3 — Problem Solving (8 Tình huống 3.1 → 3.8)

### 3.1. Miễn phí 15 phút đầu
1. **Phân tích nguyên nhân / Risk:** Quy tắc mới cho phép gửi `<= 15 phút` được `0đ`, xung đột trực tiếp với REQ-02 ("tối thiểu 1 giờ") và REQ-03/04 (giá tối thiểu `5.000đ`/`20.000đ`). Rủi ro lớn nhất là: (a) tách rời việc làm tròn giờ với tính phí khiến mất thông tin `<= 15 phút`, hoặc (b) nếu áp dụng giảm `0đ` sai vị trí có thể vô tình miễn luôn cả phụ thu mất vé `50.000đ` (REQ-12) hoặc cho `0` giờ vào `parking_fee` làm vướng `INVALID_HOURS`.
2. **Hàm / REQ chịu ảnh hưởng:** `parked_hours`, `parking_fee`, `ParkingLot.check_out`; ảnh hưởng `REQ-02`, `REQ-03`, `REQ-04`, `REQ-10`, `REQ-12`.
3. **Thay đổi dự kiến / Thứ tự xử lý với mức trần:**
   - Giữ `parking_fee` tính theo giờ và có mức trần cho phí gửi bình thường; miễn phí 15 phút áp dụng ở bước tính phí gửi (tính tổng phút `0..15` → phí gửi `0đ`), **không** áp dụng mức trần vào phụ thu mất vé `50.000đ` (nếu gửi 10 phút nhưng mất vé vẫn phải trả `0 + 50.000 = 50.000đ`).
   - Các giá trị biên mới (phút): `0`, `15` (miễn phí `0đ`), `16` (lên 1 giờ → `5.000đ`/`20.000đ`), `60` (1 giờ), `61` (2 giờ).
4. **Thiết kế test case:**
   - `test_edge_free_within_15_minutes` (`edge`): check-out CAR sau `15 phút` (`08:00 -> 08:15`), `lost_ticket=False`.
   - `test_edge_16_minutes_charges_one_hour` (`edge`): check-out CAR sau `16 phút` (`08:00 -> 08:16`), `lost_ticket=False`.
   - `test_edge_10_minutes_with_lost_ticket` (`edge`): check-out MOTORBIKE sau `10 phút` với `lost_ticket=True`.
5. **Expected & Evidence / Cách kiểm chứng:**
   - `15 phút` → trả về `0`, `revenue` tăng `0`, `occupied` giảm 1.
   - `16 phút` → trả về `20_000`, `revenue` tăng `20_000`.
   - `10 phút + lost_ticket=True` → trả về `50_000`, `revenue` tăng `50_000`. Kiểm chứng bằng bảng `Traceability` cập nhật thêm biên 15/16 phút.

### 3.2. Biển số gõ chữ thường (`"59a-12345"` khi vào, `"59A-12345"` khi ra)
1. **Phân tích nguyên nhân / Risk:** Khi nhân viên gõ chữ thường `"59a-12345"`, hiện tại `is_valid_plate` trả `False` khiến `check_in` báo `NOT_ALLOWED`. Nếu tự động chuẩn hóa `.upper()` lúc `check_in` mà không chuẩn hóa ở `check_out`/`blacklist`/`debts`, sẽ gây lệch key trong dictionary (`"59a-12345"` khác `"59A-12345"`), dẫn đến `NOT_INSIDE` lúc ra hoặc lọt xe trong `blacklist`.
2. **Hàm / REQ chịu ảnh hưởng:** `is_valid_plate`, `ParkingLot.can_enter`, `check_in`, `check_out`; ảnh hưởng `REQ-01`, `REQ-06`, `REQ-07`, `REQ-09`, `REQ-10`, `REQ-11`.
3. **Câu hỏi cho BA/PO & Thay đổi dự kiến:**
   - **Câu hỏi BA/PO:** Hệ thống từ chối chặt chẽ chữ thường (`case-sensitive` theo REQ-01 "1 chữ hoa") để bắt nhập lại, hay tự động chuẩn hóa thành chữ hoa (`.strip().upper()`) ở cả đầu vào `check_in`, `check_out`, `can_enter`?
   - **Nếu từ chối chặt:** giữ nguyên `re.fullmatch(r"[0-9]{2}[A-Z]-[0-9]{5}", plate)`.
   - **Nếu tự động chuẩn hóa:** tạo helper `normalize_plate(plate) = plate.strip().upper()` dùng thống nhất tại mọi điểm vào (`can_enter`, `check_in`, `check_out`).
4. **Thiết kế test case:**
   - *Quyết định A (từ chối chặt):* `test_negative_lowercase_plate_rejected` (`negative`): `check_in("59a-12345", "CAR", IN_TIME)`.
   - *Quyết định B (chuẩn hóa hoa):* `test_positive_lowercase_check_in_uppercase_check_out` (`positive`): `check_in("59a-12345", "CAR", 08:00)` rồi `check_out("59A-12345", 09:00)`.
5. **Expected & Evidence / Cách kiểm chứng:**
   - Quyết định A: ném `ValueError("NOT_ALLOWED")`, `occupied == 0`, `inside == {}`.
   - Quyết định B: `check_in` thành công (`"59A-12345"` trong `inside`), `check_out("59A-12345", ...)` trả về `20_000`, `occupied == 0`, `inside == {}`.

### 3.3. Check-out với giờ ra sai (`time_out < time_in`)
1. **Phân tích nguyên nhân / Risk:** Do lệch đồng hồ máy trạm, `time_out < time_in` làm `parked_hours` ném `ValueError("INVALID_TIME")`. Rủi ro nghiêm trọng là nếu `check_out` đã xóa xe khỏi `inside` hoặc giảm `occupied` trước khi gọi `parked_hours`, ngoại lệ sẽ để lại trạng thái bãi xe bị sai lệch (xe bị xóa mất dù chưa thu tiền/chưa sửa giờ).
2. **Hàm / REQ chịu ảnh hưởng:** `parked_hours`, `ParkingLot.check_out`; ảnh hưởng `REQ-02`, `REQ-10`, `REQ-11`.
3. **Thay đổi dự kiến:** Bảo đảm `ParkingLot.check_out` tính `parked_hours(time_in, time_out)` và `parking_fee(...)` hoàn tất **trước** khi `del self.inside[plate]`, `self.occupied -= 1`, `self.revenue += fee` (hiện tại v2 đã đặt đúng thứ tự). Cần bổ sung log cảnh báo lệch giờ cho vận hành nhưng không biến đổi state.
4. **Thiết kế test case:**
   - `test_negative_check_out_invalid_time_keeps_state` (`negative`): bãi có 1 xe `"59A-12345"` vào lúc `08:00`, gọi `check_out("59A-12345", 07:30)`.
   - `test_negative_check_out_invalid_time_with_lost_ticket_keeps_revenue` (`negative`): `revenue` đang là `20_000`, gọi `check_out("59A-12345", 07:59, lost_ticket=True)`.
5. **Expected & Evidence / Cách kiểm chứng:**
   - Cả 2 test đều ném `ValueError("INVALID_TIME")`.
   - State sau lỗi: `occupied == 1`, `"59A-12345"` vẫn còn nguyên trong `inside`, `revenue` không đổi (`0` ở test 1, `20_000` ở test 2). Bằng chứng thực tế là `TC-069` trong `test_parking_lot.py` đã kiểm chứng điều này.

### 3.4. Test phụ thuộc thứ tự (xanh trên máy A, đỏ trên máy B)
1. **Phân tích nguyên nhân / Risk:** Nguyên nhân gốc là vi phạm **Test Isolation** (tồn tại biến toàn cục/thuộc tính lớp dùng chung như `lot = ParkingLot(2)` ngoài hàm, hoặc dữ liệu sót lại từ test trước làm biến đổi `occupied`, `inside`, `debts`, `blacklist`, `revenue`). Khi đổi thứ tự chạy giữa 2 máy (ví dụ chạy theo alphabet vs `pytest-randomly`), test đọc state bị ô nhiễm sẽ FAIL ngẫu nhiên.
2. **Hàm / REQ chịu ảnh hưởng:** Toàn bộ các lớp test có state (`TestReq06` → `TestReq12`) và biến dùng chung `ParkingLot`.
3. **Cách tìm test gây ảnh hưởng & Cách sửa:**
   - **Tìm nguyên nhân:** (1) Chạy riêng test bị đỏ (`pytest file.py::TestClass::test_x`) — nếu chạy riêng lại PASS thì chắc chắn mất isolation; (2) Dùng binary search / cắt nửa danh sách test hoặc chạy với thứ tự đảo ngược để tìm đúng test làm bẩn state.
   - **Cách sửa:** Xóa bỏ mọi instance `ParkingLot` toàn cục/cấp lớp; gom vào lớp cha `ParkingLotCase` dùng `setup_method` để tạo mới `self.lot = ParkingLot(2)` trước mỗi test và `teardown_method` dọn dẹp sau mỗi test.
4. **Thiết kế test case:**
   - `test_isolation_check_in_then_fresh_lot_1` (`positive`): `self.lot.check_in("59A-12345", "CAR", IN_TIME)`.
   - `test_isolation_fresh_lot_starts_empty_2` (`edge`): kiểm tra `self.lot.occupied == 0` ngay sau test trên, đồng thời kiểm tra chạy ngược thứ tự (`test_2` trước `test_1`).
5. **Expected & Evidence / Cách kiểm chứng:**
   - Chạy xuôi, chạy ngược hay chạy đơn lẻ từng test đều `PASS` (`occupied == 0` ở đầu mỗi test).

### 3.5. Đổi giá giữ xe (`CAR`: 25.000đ cho 2 giờ đầu, trần 250.000đ)
1. **Phân tích nguyên nhân / Risk:** Thay đổi bảng giá `PRICE["CAR"]` từ `(20_000, 2, 10_000, 200_000)` sang `(25_000, 2, 10_000, 250_000)` làm thay đổi mốc chạm trần (từ 20h lên 25h: `25.000 + 22*10.000 = 245.000` tại 24h; `25.000 + 23*10.000 = 255.000` → trần `250.000` tại 25h). Rủi ro: quên cập nhật test data hoặc ảnh hưởng dây chuyền tới doanh thu `check_out` và `lost_ticket` của ô tô.
2. **Hàm / REQ chịu ảnh hưởng:** Hằng số `PRICE["CAR"]`, `parking_fee`, `ParkingLot.check_out`; ảnh hưởng `REQ-04`, `REQ-10`, `REQ-12`.
3. **Thay đổi dự kiến & Phạm vi Regression:**
   - Cập nhật `REQ-04` trong `REQUIREMENTS`, cập nhật `PRICE["CAR"]` trong `parking_app.py`.
   - Cập nhật bảng test data & expected cho `TestReq04CarFee` (`1h->25.000`, `2h->25.000`, `3h->35.000`, `24h->245.000`, `25h->250.000`) và các test `check_out` ô tô ở `TestReq10`, `TestReq12`.
   - **Phạm vi Regression:** Chạy lại toàn bộ 100% test suite (76 tests) để đảm bảo `MOTORBIKE` (REQ-03) và các REQ khác không bị ảnh hưởng ngoài ý muốn.
4. **Thiết kế test case:**
   - `test_edge_car_new_base_and_first_extra_hour` (`edge`): `parking_fee("CAR", 2)` và `parking_fee("CAR", 3)`.
   - `test_edge_car_new_cap_boundaries` (`edge`): `parking_fee("CAR", 24)` và `parking_fee("CAR", 25)`.
5. **Expected & Evidence / Cách kiểm chứng:**
   - `2h` → `25_000`, `3h` → `35_000`, `24h` → `245_000`, `25h` → `250_000`.
   - Xuất `reports/v3` xác nhận `76/76 PASS`, `12/12 REQ`.

### 3.6. Gửi xe qua đêm nhiều ngày (trần theo lượt hay theo ngày?)
1. **Phân tích nguyên nhân / Risk:** REQ-03/04 chỉ ghi "tối đa 30.000đ" / "tối đa 200.000đ" mà không nói rõ là mức trần **cho cả lượt gửi** hay **mỗi ngày (24h)**. Nếu xe gửi 3 ngày (72 giờ): hiểu theo lượt chỉ thu `30.000đ` (xe máy) hoặc `200.000đ` (ô tô), còn hiểu theo ngày có thể thu tới `90.000đ` / `600.000đ` — chênh lệch doanh thu rất lớn.
2. **Hàm / REQ chịu ảnh hưởng:** `parking_fee`, `parked_hours`, `ParkingLot.check_out`; ảnh hưởng `REQ-03`, `REQ-04`, `REQ-10`, `REQ-12`.
3. **Câu hỏi cho BA/PO & Thay đổi dự kiến:**
   - **Câu hỏi BA/PO:** (1) Mức trần 30.000đ / 200.000đ áp dụng một lần cho **toàn bộ lượt gửi** hay reset **mỗi chu kỳ 24 giờ** (hoặc tính qua mốc 00:00)? (2) Nếu tính theo ngày, phần giờ lẻ của ngày cuối có cộng theo gói đầu (4h/2h) hay tính theo đơn giá giờ thêm cho đến trần ngày đó?
   - **Thay đổi dự kiến:** Hiện tại `parking_fee` đang cài đặt trần theo **một lượt gửi** (`min(fee, cap)`). Nếu chuyển sang theo ngày (`24h`), cần tách `full_days, rem_hours = divmod(hours, 24)` và tính phí từng ngày áp trần `cap`.
4. **Thiết kế test case (cho 2 cách hiểu với `MOTORBIKE`, `hours = 48`):**
   - *Cách hiểu 1 (trần theo lượt):* `test_edge_48h_motorbike_cap_per_visit` (`edge`): `parking_fee("MOTORBIKE", 48)`.
   - *Cách hiểu 2 (trần theo mỗi 24h):* `test_edge_48h_motorbike_cap_per_day` (`edge`): `parking_fee("MOTORBIKE", 48)` (và `hours = 25`: 1 ngày 30k + 1h dư).
5. **Expected & Evidence / Cách kiểm chứng:**
   - Cách hiểu 1: `48h` → `30_000`.
   - Cách hiểu 2: `48h` → `60_000` (`2 × 30_000`), `25h` → `30_000 + 5_000 = 35_000` (hoặc `32_000` tùy câu trả lời BA về giờ dư). Phải chốt văn bản xác nhận của BA/PO trước khi code.

### 3.7. Report `100% PASS` nhưng `req_covered = 9/12`
1. **Phân tích nguyên nhân / Risk:** Pass rate `100%` chỉ có nghĩa là các test **đã viết** đều pass, nhưng 3 requirement còn lại chưa hề có test case (hoặc đặt tên lớp sai quy ước nên `UNMAPPED` trong traceability). Phát hành khi còn `3/12` REQ chưa kiểm thử đồng nghĩa 25% đặc tả nghiệp vụ hoàn toàn không có lưới an toàn, rủi ro lỗi nghiêm trọng trên production cực cao.
2. **Hàm / REQ chịu ảnh hưởng:** `test_report.py` (`build_report`, `trace`), các REQ chưa có test hoặc lớp đặt tên sai (`UNMAPPED`).
3. **Kết luận & Đề xuất tiêu chí phát hành (Release Gate / Exit Criteria):**
   - **Kết luận:** **KHÔNG ĐƯỢC phép phát hành.**
   - **Tiêu chí phát hành tối thiểu:** (1) `req_covered == 12/12` (100% requirement đều có ít nhất positive/negative/edge test, 0 dòng `NOT TESTED` hay `UNMAPPED`); (2) `FAIL == 0` và `BLOCKED == 0` (`pass_rate_% == 100%`); (3) `line_cov_% >= 95%` và `branch_cov_% >= 90%`; (4) Không còn defect `Critical`/`Major` ở trạng thái Open; (5) Mutation score đạt ngưỡng (tiêu diệt các mutant trọng yếu).
4. **Thiết kế test case (kiểm tra cơ chế `build_report`):**
   - `test_traceability_detects_missing_req` (`negative`): chạy `build_report` với tập test thiếu `REQ-12`.
   - `test_traceability_full_12_of_12` (`positive`): chạy đủ 12 lớp `TestReq01`..`TestReq12`.
5. **Expected & Evidence / Cách kiểm chứng:**
   - Trường hợp thiếu REQ: sheet `Traceability` hiển thị `REQ-12` có `PASS=0, FAIL=0, result="NOT TESTED"`, `Summary` ghi `req_covered="11/12"` → chặn release.
   - Trường hợp đủ: `req_covered="12/12"`, mọi REQ đều `result="PASS"`.

### 3.8. Line coverage `100%` vẫn sống mutant "bỏ mức trần"
1. **Phân tích nguyên nhân / Risk:** Trong hàm `parking_fee`:
   ```python
   fee = base + max(0, hours - base_hours) * extra
   return min(fee, cap)
   ```
   Dòng `return min(fee, cap)` không có nhánh `if/else` tường minh ở cấp câu lệnh. Nếu tất cả test đều dùng `hours` nhỏ (ví dụ `MOTORBIKE` chỉ test `1..10h`, `CAR` chỉ test `1..10h`), thì `fee <= cap` luôn đúng. Dòng `return min(fee, cap)` vẫn chạy qua (**line coverage = 100%**), nhưng khi sửa thành `return fee` (bỏ mức trần), kết quả hoàn toàn không đổi → mutant sống sót!
2. **Hàm / REQ chịu ảnh hưởng:** `parking_fee` (`REQ-03`, `REQ-04`), `ParkingLot.check_out` (`REQ-10`, `REQ-12`).
3. **Thay đổi dự kiến:** Bổ sung Boundary Value Analysis cho vùng **trên mức trần** (với `MOTORBIKE`: `16h`, `17h`, `20h`; với `CAR`: `19h`, `20h`, `21h`, `25h`) để buộc `fee > cap` xảy ra thực sự.
4. **Thiết kế test case:**
   - `test_edge_motorbike_cap_kill_mutant` (`edge`): `parking_fee("MOTORBIKE", 17)` và `parking_fee("MOTORBIKE", 20)`.
   - `test_edge_car_cap_kill_mutant` (`edge`): `parking_fee("CAR", 21)`.
5. **Expected & Evidence / Cách kiểm chứng:**
   - `parking_fee("MOTORBIKE", 17)` expected `30_000` (mutant trả `31_000` → FAIL → Killed).
   - `parking_fee("CAR", 21)` expected `200_000` (mutant trả `210_000` → FAIL → Killed).
   - Thực tế trong bài làm này, **Mutant M2 ("bỏ mức trần") đã bị tiêu diệt với `5 failed, 71 passed`**.

---

## 10. Phần 4 — Interview Questions & Code Review

### 10.1. Trả lời 20 câu hỏi phỏng vấn (kèm liên hệ EduParking)

1. **Test Pyramid gồm những tầng nào? Vì sao unit test nên nhiều nhất?**
   - Gồm 3 tầng từ đáy lên đỉnh: **Unit Test** (nhiều nhất) → **Integration / API Test** → **UI / End-to-End Test** (ít nhất). Unit test nhanh, rẻ, chạy cô lập không cần DB/UI nên dễ khoanh vùng lỗi ngay lập tức.
   - *EduParking:* 76 unit test chạy trực tiếp hàm Python chỉ mất ~0.07 giây để kiểm hết 12 REQ.
2. **Ice-cream Cone là gì và gây hậu quả gì?**
   - Là mô hình đảo ngược Test Pyramid: ít unit test, lạm dụng quá nhiều UI/manual test ở đỉnh. Hậu quả: bộ test chạy cực chậm, dễ vỡ (flaky) khi đổi giao diện, chi phí bảo trì cao và phát hiện bug muộn.
   - *EduParking:* Nếu không có unit test cho `parking_fee` và `parked_hours`, phải mở giao diện bấm check-in/check-out hàng chục lần chỉ để thử các mốc 4, 5, 16, 17 giờ.
3. **Unit test khác API test và UI test thế nào? Lấy ví dụ EduParking.**
   - **Unit test:** gọi trực tiếp 1 hàm/phương thức trong bộ nhớ; **API test:** gửi HTTP request kiểm tra endpoint, status code, JSON và tương tác DB; **UI test:** giả lập thao tác người dùng trên trình duyệt/app.
   - *EduParking:* Unit test gọi `parking_fee("CAR", 3) == 30_000`; API test gọi `POST /api/check-out` kiểm HTTP 200; UI test mở web bãi xe, gõ biển số `"59A-12345"` và kiểm tra số tiền hiển thị trên màn hình.
4. **Arrange–Act–Assert là gì? Vì sao một test chỉ nên có một Act?**
   - AAA chia mỗi test thành 3 phần rõ ràng: **Arrange** (chuẩn bị dữ liệu/state), **Act** (gọi đúng hành động cần kiểm tra), **Assert** (so sánh kết quả với expected). Chỉ có 1 Act giúp khi test FAIL ta biết chính xác hành động nào sai mà không phải đoán giữa nhiều lời gọi.
   - *EduParking:* Trong `TestReq10CheckOut`, Arrange là chuẩn bị `time_out = OUT_TIME`, Act chỉ gọi 1 lần `self.lot.check_out(...)`, Assert kiểm tra `fee`, `occupied`, `inside`, `revenue`.
5. **Thế nào là tên test tốt? Sửa tên `test1`, `test_ok`.**
   - Tên test tốt phải nêu rõ **phân loại/đối tượng + điều kiện đầu vào + kết quả kỳ vọng** để chỉ đọc tên là hiểu bài test kiểm chứng hành vi gì (và tương thích tool report).
   - *EduParking:* Sửa `test1` → `test_edge_60_minutes_returns_1_hour`; sửa `test_ok` → `test_positive_valid_plate_can_enter`.
6. **Assertion FAIL thì các dòng sau trong cùng test có chạy không?**
   - **Không.** Khi một `assert` thất bại, Python ném `AssertionError` và dừng ngay hàm test đó; các dòng `assert` phía sau bị bỏ qua (nhưng `teardown_method` vẫn chạy).
   - *EduParking:* Trong `test_positive_check_out_returns_fee_and_updates_state`, nếu `assert fee == 5_000` fail thì 3 dòng kiểm tra `occupied`, `inside`, `revenue` phía sau sẽ không được chạy trong lần đó.
7. **Vì sao không so sánh float bằng `==`? Tiền nên dùng kiểu gì?**
   - Số thực dấu phẩy động (IEEE 754) có sai số biểu diễn nhị phân (ví dụ `0.1 + 0.2 != 0.3` hoặc `1 / 3 * 100`). Tiền tệ nên dùng **số nguyên (`int`) theo đơn vị nhỏ nhất** (đồng/cent) hoặc `decimal.Decimal` để tránh sai số làm tròn.
   - *EduParking:* `occupancy_rate(1, 3)` dùng `pytest.approx(33.3333, abs=1e-4)`; còn tiền gửi xe (`5_000`, `20_000`, `50_000`) dùng `int` nên so sánh chính xác bằng `==`.
8. **`pytest.raises` có `match` khác gì không có `match`?**
   - Không có `match` chỉ kiểm tra đúng loại Exception (bất kỳ thông điệp nào cũng pass); có `match="..."` còn kiểm tra thông điệp lỗi khớp biểu thức chính quy, tránh bắt nhầm một lỗi `ValueError` khác.
   - *EduParking:* Trong `check_in`, cả `NOT_ALLOWED`, `INVALID_VEHICLE`, `LOT_FULL`, `ALREADY_INSIDE` đều ném `ValueError`; phải dùng `match="ALREADY_INSIDE"` mới không bắt nhầm `LOT_FULL`.
9. **`assert x is True` khác `assert x` thế nào?**
   - `assert x` kiểm tra **truthiness** (mọi giá trị khác rỗng/`0`/`False`/`None`, kể cả `1`, `"abc"`, `[1]`, đều pass). `assert x is True` kiểm tra **đồng nhất đối tượng `bool` `True`**, từ chối `1` hay chuỗi không rỗng.
   - *EduParking:* Với `can_enter("59A-12345")`, dùng `assert allowed is True` bảo đảm hàm trả đúng kiểu `bool` (`True`/`False`) chứ không vô tình trả về số nợ `0` hoặc chuỗi biển số.
10. **Setup và teardown chạy khi nào? Teardown có chạy khi test FAIL không?**
    - `setup_method` chạy **trước mỗi** phương thức test; `teardown_method` chạy **sau mỗi** phương thức test. **Có**, `teardown_method` luôn chạy kể cả khi test FAIL (trừ khi chính `setup_method` bị lỗi).
    - *EduParking:* Trong `ParkingLotCase`, dù test ở v1 FAIL (`TC-065`), `teardown_method` vẫn dọn sạch `inside`, `debts`, `blacklist` trước khi test kế tiếp chạy `setup_method`.
11. **Test isolation là gì? Dấu hiệu mất isolation?**
    - Test isolation là nguyên tắc mỗi test hoàn toàn độc lập, không dùng chung state có thể thay đổi và không phụ thuộc thứ tự chạy. Dấu hiệu mất isolation: **chạy cả bộ thì FAIL, chạy riêng test đó lại PASS** (hoặc đổi thứ tự chạy ra kết quả khác).
    - *EduParking:* Nếu khai báo `lot = ParkingLot(2)` ở ngoài class test, test của `REQ-07` check-in đầy 2 xe sẽ làm test của `REQ-06` kiểm tra bãi trống bị `LOT_FULL`.
12. **`parametrize` khác vòng lặp `for` trong test ở điểm nào?**
    - Trong vòng lặp `for`, nếu phần tử đầu tiên FAIL thì test dừng ngay, không kiểm tra các phần tử còn lại và chỉ tính là 1 test case. `@pytest.mark.parametrize` tách mỗi bộ dữ liệu thành 1 test case độc lập: 1 case FAIL các case khác vẫn chạy và hiển thị rõ từng case trong báo cáo.
    - *EduParking:* `test_edge_exact_minute_boundaries` dùng `@pytest.mark.parametrize` cho 6 mốc phút; ở v1 dù 60p và 120p FAIL, các mốc 0p, 1p, 59p, 61p vẫn chạy hết và báo cáo PASS rõ ràng.
13. **Phân biệt `positive`, `negative`, `edge` với `parking_fee`.**
    - **Positive:** đầu vào hợp lệ tiêu biểu (happy path), vd `("MOTORBIKE", 6) -> 9_000`; **Negative:** đầu vào không hợp lệ kiểm tra xử lý lỗi, vd `("MOTORBIKE", 0) -> INVALID_HOURS` hoặc `("TRUCK", 2) -> INVALID_VEHICLE`; **Edge:** các giá trị tại điểm biên chuyển vùng, vd `MOTORBIKE` tại `1, 4, 5, 16, 17` giờ.
14. **Boundary Value Analysis (BVA) và Equivalence Partitioning (EP) giúp viết unit test ra sao?**
    - **EP** chia miền đầu vào thành các lớp tương đương (đại diện chỉ cần chọn 1 giá trị mỗi lớp, tránh test thừa); **BVA** tập trung vào chính các điểm biên giữa các lớp (nơi lập trình viên hay nhầm `<` với `<=`, `+1` với `-1`).
    - *EduParking:* EP chia `hours` của `MOTORBIKE` thành 4 vùng (`<1`, `1..4`, `5..16`, `>=17`); BVA giúp chọn ngay các test edge `0, 1, 4, 5, 16, 17` và phát hiện lỗi `<= DEBT_LIMIT` tại biên `100.000đ` của `REQ-06`.
15. **Vì sao phải kiểm tra state khi thao tác bị từ chối?**
    - Vì hàm có thể ném đúng ngoại lệ như mong đợi nhưng lại âm thầm sửa đổi dữ liệu trước dòng `raise`, làm sai lệch trạng thái hệ thống về sau.
    - *EduParking:* Ở v1, khi xe đang ở trong bãi check-in lại, `check_in` vẫn ném đúng `ALREADY_INSIDE` nhưng đã cộng `self.occupied += 1` trước đó (`DEF-03`). Chỉ kiểm tra state mới bắt được lỗi này.
16. **Line coverage và branch coverage khác nhau thế nào?**
    - **Line coverage** đo tỉ lệ dòng lệnh được thực thi ít nhất 1 lần; **Branch coverage** đo tỉ lệ nhánh rẽ (`True` và `False` của mọi `if`/`and`/`or`) đã được đi qua. Một dòng `if x:` chạy nhánh `True` là đạt 100% line cho dòng đó, nhưng branch coverage chỉ đạt 50% nếu chưa test nhánh `False`.
    - *EduParking:* `test_negative_invalid_vehicle_check_in` giúp đi qua nhánh `True` của `if vehicle not in PRICE` bên trong `ParkingLot.check_in`, giúp branch coverage đạt `100%` (`20/20`).
17. **Coverage 100% có bảo đảm hết lỗi không? Dẫn chứng.**
    - **Không.** Coverage chỉ cho biết code có được chạy qua hay không, không đánh giá assertion có đúng và đủ với requirement hay chưa.
    - *EduParking:* Trên phiên bản `v1`, bộ test đạt **100.0% line coverage và 100.0% branch coverage**, nhưng vẫn tồn tại **4 defect (`DEF-01` → `DEF-04`)** làm 10 test case FAIL.
18. **Mutant bị killed nghĩa là gì? Mutant tương đương là gì?**
    - **Mutant bị killed** nghĩa là khi cố tình sửa sai một chi tiết trong code ứng dụng, bộ unit test chạy lại và có ít nhất 1 test FAIL (phát hiện được lỗi cài cắm). **Mutant tương đương (Equivalent Mutant)** là bản sửa về mặt cú pháp khác bản gốc nhưng cho cùng kết quả trên mọi đầu vào nên không thể bị test nào giết.
    - *EduParking:* Mutant `M2` (`return min(fee, cap)` → `return fee`) bị kill bởi 5 test; còn đổi `max(1, (minutes + 59) // 60)` thành `1 if minutes == 0 else (minutes + 59) // 60` là mutant tương đương.
19. **FAIL do ứng dụng và FAIL do test: phân biệt bằng cách nào?**
    - Kiểm tra 3 bước trước khi kết luận: (1) Đối chiếu lại `expected` xem suy luận từ requirement có đúng không; (2) Kiểm tra dữ liệu `Arrange` và điều kiện setup của test; (3) Chạy riêng test đó xem có phải do mất isolation không. Nếu cả 3 đều chuẩn thì FAIL do lỗi ứng dụng.
    - *EduParking:* `TC-020` kỳ vọng `parked_hours(08:00, 09:00) == 1` đúng với REQ-02 ("đúng 60 phút tính 1 giờ"), dữ liệu đúng và chạy riêng vẫn trả `2` → chắc chắn FAIL do lỗi ứng dụng (`DEF-01`).
20. **Nguyên tắc FIRST gồm gì? Bài của em đáp ứng ra sao?**
    - **F**ast (nhanh), **I**ndependent/Isolated (độc lập), **R**epeatable (lặp lại được), **S**elf-validating (tự kết luận PASS/FAIL), **T**imely/Thorough (viết kịp thời, bao quát).
    - *EduParking:* 76 test chạy xong trong `~0.07s` (**F**); tách biệt hoàn toàn nhờ hàm thuần & `setup_method` (**I**); truyền `datetime` tường minh, không phụ thuộc đồng hồ hệ thống (**R**); dùng `assert` và `pytest.raises` tự động hoàn toàn (**S**); bao phủ 12/12 REQ, 100% coverage và 8/8 mutant bị tiêu diệt (**T**).

### 10.2. Phân tích & Sửa lỗi 4 bài Code Interview (Mục 4.1)

#### Bài A — Không bao giờ đỏ
- **Nguyên nhân:** Nếu `parking_fee("TRUCK", 1)` **không** ném ngoại lệ `ValueError`, khối `try` chạy xong bình thường, khối `except` bị bỏ qua và hàm kết thúc êm thấm → `pytest` kết luận **PASS** (false positive)!
- **Code sửa lại:**
  ```python
  def test_negative_unknown_vehicle():
      with pytest.raises(ValueError, match="INVALID_VEHICLE"):
          parking_fee("TRUCK", 1)
  ```

#### Bài B — Hai lệnh trong `pytest.raises`
- **Nguyên nhân:** Biển số `"59A-1111"` chỉ có **4 chữ số** cuối (thiếu 1 số so với chuẩn `NNL-NNNNN`), nên ngay ở lệnh `check_in` **đầu tiên**, `can_enter("59A-1111")` trả `False` và ném `ValueError("NOT_ALLOWED")`. `pytest.raises(ValueError)` không có `match` bắt luôn lỗi `NOT_ALLOWED` ở dòng 1, bỏ qua dòng 2 và báo PASS dù chưa bao giờ kiểm tra `ALREADY_INSIDE`! Ngoài ra, không bao giờ được đặt cả lệnh setup lẫn lệnh act cần ném lỗi chung trong một khối `with pytest.raises`.
- **Code sửa lại:**
  ```python
  def test_negative_same_plate():
      lot = ParkingLot(2)
      lot.check_in("59A-11111", "CAR", IN)        # Arrange: biển số đúng 5 chữ số
      with pytest.raises(ValueError, match="ALREADY_INSIDE"):  # Act & Assert: chỉ 1 lệnh
          lot.check_in("59A-11111", "CAR", IN)
      assert lot.occupied == 1
  ```

#### Bài C — Expected chép lại code
- **Nguyên nhân:** `expected = 5_000 + max(0, hours - 4) * 2_000` sao chép nguyên công thức cài đặt trong `parking_fee` (và thậm chí còn thiếu `min(..., 30_000)`!). Đây là lỗi "tautological test": nếu dev và người viết test đều chép chung một công thức sai thì test vẫn PASS. Expected phải là một giá trị cụ thể tính tay độc lập từ requirement (`hours = 6` → 4h đầu `5.000` + 2h thêm `4.000` = `9_000`).
- **Code sửa lại:**
  ```python
  def test_positive_motorbike_6_hours_fee():
      hours = 6                                   # Arrange
      fee = parking_fee("MOTORBIKE", hours)       # Act
      assert fee == 9_000                         # Assert: 5.000 + (6 - 4) * 2.000
  ```

#### Bài D — Dùng chung dữ liệu
- **Nguyên nhân:** `lot = ParkingLot(1)` là biến cấp lớp (class attribute) dùng chung cho tất cả các test trong `TestLot`. Khi `test_positive_check_in` chạy trước, nó làm `lot.occupied` tăng lên `1`; đến lượt `test_positive_lot_starts_empty` chạy sau, `self.lot.occupied` lúc này bằng `1` thay vì `0` nên **FAIL** (nếu chạy riêng test thứ 2 lại PASS — mất test isolation).
- **Code sửa lại:**
  ```python
  class TestLot:
      def setup_method(self):
          self.lot = ParkingLot(1)

      def test_positive_check_in(self):
          self.lot.check_in("59A-11111", "CAR", IN)
          assert self.lot.occupied == 1

      def test_positive_lot_starts_empty(self):
          assert self.lot.occupied == 0
  ```

---

## 11. Tự đánh giá theo Rubric & Checklist trước khi nộp

### 11.1. Tự đánh giá theo Rubric (100 điểm)

| Tiêu chí | Điểm tối đa | Tự đánh giá | Căn cứ đạt được |
| --- | :---: | :---: | --- |
| Part 1 – Test data & thiết kế | 15 | **15** | Đủ 12 REQ, 76 test cases (20 pos / 25 neg / 31 edge), expected suy diễn độc lập |
| Part 1 – Unit test | 15 | **15** | 76 test (≥ 36), AAA chuẩn, đủ 4 assertion & 8 mã lỗi, `setup_method`, 14 hàm `@pytest.mark.parametrize`, kiểm state toàn diện |
| Part 1 – Test Report | 10 | **10** | Đủ `reports/v1` & `reports/v2` (XLSX, HTML, CSV, XML, PNG), traceability `12/12` (0 `UNMAPPED`), line `100%`, branch `100%` |
| Part 2 – Evidence & giải thích | 10 | **10** | Đủ E01–E12, trả lời đầy đủ 5 câu hỏi mục 2.2 kèm bằng chứng thực tế |
| Part 2 – Defect, regression, mutant | 15 | **15** | 4 defect report đúng 7 trường & root cause; v2 đạt `76/76 PASS`; 8/8 mutant bị killed + ví dụ equivalent mutant |
| Part 3 – Problem Solving | 20 | **20** | Giải quyết đủ 8 tình huống (3.1–3.8), đủ 5 bước phân tích + test + expected |
| Part 4 – Interview & code review | 15 | **15** | Trả lời đủ 20 câu hỏi có liên hệ EduParking; phân tích & sửa đúng 4 bài Code Interview A–D |
| **Tổng điểm tự đánh giá** | **100** | **100** | Đạt toàn bộ chỉ tiêu bắt buộc và nâng cao |

### 11.2. Checklist trước khi nộp

- [x] Chỉ làm trên EduParking, không nộp lại test/code EduLibrary.
- [x] Đủ 12 REQ trong traceability (`12/12`), không có `UNMAPPED`.
- [x] `76` test thực thi (≥ 36); `20` positive, `25` negative, `31` edge (mỗi loại ≥ 10).
- [x] Đủ 4 loại assertion; không test thiếu assertion; đảm bảo test isolation (`setup_method`).
- [x] Không dùng `unittest.mock` và `@pytest.fixture`.
- [x] Giữ nguyên `parking_app_v1.py` và có đầy đủ `reports/v1` (10 FAIL) & `reports/v2` (0 FAIL, không sửa bộ test).
- [x] Đủ 4 defect report chi tiết, 8/8 mutant bị tiêu diệt, coverage 100% line & branch.
- [x] Hoàn thiện Phần 3 (3.1–3.8) và Phần 4 (20 câu + 4 bài code review).
- [x] Notebook `23110146_PhamNgocHao_STLab03.ipynb` đã chạy lưu output; có `README.md` chạy được từ môi trường sạch, không chứa mật khẩu/token.

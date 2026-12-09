# Báo cáo cá nhân Day 23 · Cabin Data QC

- MSSV: 2A202603199
- Họ và tên: Nguyễn Tuấn Hưng
- Tên nhóm: HaiDang — K5-L2, ca sáng

## Phần việc và bằng chứng

Theo phân công trong `TEAM.md`, tôi phụ trách **kiểm chéo độc lập lần hai**: rà lại các cờ hồ sơ (`hoso`), DMS (`dms`) và OMS (`oms`), đối chiếu điều kiện của từng issue với bảng dữ liệu nguồn, rồi bàn giao kết quả cho reviewer Nguyễn Hải Đăng.

### 1. Đối chiếu số liệu lần hai

- Viết và chạy `src/doi_chieu_doc_lap.py`, đọc trực tiếp CSV/JSON của `lo/CAB-B01` thay vì import hoặc gọi lại các hàm trong `src/kiem_cabin.py`.
- Đối chiếu đủ 55 issue hiện có: 26 hồ sơ, 17 DMS và 12 OMS. Kết quả kỹ thuật khớp **55/55**, trong đó bao phủ đủ **12/12 cờ OMS mức cao**.
- Lưu kết quả từng issue trong `ket-qua/kiem_cheo.csv`, với mã issue, phần, đối tượng, vị trí, quy tắc, bằng chứng đọc trực tiếp, công cụ và trạng thái xác nhận.
- Tổng hợp phương pháp và kết luận trong `ket-qua/bien_ban_kiem_cheo.md`; dữ liệu đầu vào `lo/` và `luyen/` được giữ nguyên.

| Hạng mục                 | Kết quả                   | Bằng chứng                                  |
| ------------------------ | ------------------------- | ------------------------------------------- |
| Issue hồ sơ              | Khớp 26/26                | `ket-qua/kiem_cheo.csv`, `lo/CAB-B01/hoso/` |
| Issue DMS                | Khớp 17/17                | `ket-qua/kiem_cheo.csv`, `lo/CAB-B01/dms/`  |
| Issue OMS                | Khớp 12/12                | `ket-qua/kiem_cheo.csv`, `lo/CAB-B01/oms/`  |
| Duyệt lại bằng chứng mẫu | Đã mở ảnh/frame tiêu biểu | `ket-qua/issue/`                            |

Kết quả này là đối chiếu số liệu trực tiếp, không thay thế việc người khác kiểm lại dữ liệu hoặc video. Việc xác nhận issue 55/55 có nghĩa điều kiện số liệu khớp, không quy đổi thành 55 lỗi độc lập hay precision 100%.

### 2. Kiểm tay các ca cần phân biệt

Các issue tiêu biểu tôi đã ghi lại trong biên bản kiểm chéo gồm:

- **I-003 / I-034 (cab_1002, 120–269):** sự kiện `phone` bị đảo mốc đầu/cuối và đoạn frame cũng không có sự kiện hợp lệ tương ứng. Cần sửa start/end cho đúng, không thêm một sự kiện trùng. Bằng chứng: `ket-qua/issue/xem_cab_1002_f194.png`.
- **I-041 (cab_1003, 154–171):** frame 162 có mắt vẫn mở, nhưng EAR thấp do offset điểm mắt làm sai vị trí. Hướng xử lý là giữ nhãn `open`, sửa điểm mắt. Bằng chứng: `ket-qua/issue/xem_cab_1003_f162.png`.
- **I-042 (cab_1004, 92–109):** frame 100 mắt nhắm thật, EAR thấp phù hợp trạng thái này. Hướng xử lý là sửa nhãn mắt từ `open` sang `closed`, không kéo điểm mắt để ép khớp nhãn sai. Bằng chứng: `ket-qua/issue/xem_cab_1004_f100.png`.
- **I-050 (ảnh 33, `ann=219`):** vùng ngực bị che và không thấy mặt nạ dây để xác nhận `belt=fastened`. Cần xem lại giới hạn che và sửa `belt=unknown`, không vẽ dây xuyên vùng che. Bằng chứng: `ket-qua/issue/xem_oms_33.png`.
- **I-051 (ảnh 38, `ann=246`):** person gán `seat=S4` theo đầu nghiêng, trong khi trung điểm hông nằm ở S3 và dây S3 đã có đủ. Cần sửa `seat=S3`, không tạo mặt nạ giả cho S4. Bằng chứng: `ket-qua/issue/xem_oms_38.png`.
- **Mẫu ngoài cờ (ảnh 36):** ghế trẻ em `ann=237` có hình trẻ nhưng không có box `person` tương ứng. Ca này được ghi vào ứng viên lỗi bỏ lọt để bàn giao kiểm lại trước khi thêm nhãn hoặc sửa bộ phát hiện.

Mục đích của việc mở bằng chứng là phân biệt “máy cờ đúng vị trí” và “cách sửa dữ liệu đúng chỗ”. Ví dụ hai cờ OMS I-050/I-051 đều là thắc mắc `thieu_mat_na`, nhưng I-050 cần sửa thuộc tính dây; I-051 cần sửa ghế gắn person.

### 3. Kiểm thử và giới hạn đánh giá

- Chạy lại 19 unit tests: cả `tests/test_qc.py` và `tests/test_rules.py` đều qua.
- Report `CAB-B01` tái tạo khớp đủ 7 cột; `validation.json` ghi flags 55, gồm 26 hồ sơ, 17 DMS và 12 OMS.
- Quy tắc TODO-1 kiểm phiếu đã thử đủ 5 ca sai và 5 ca đúng: 5 ca sai tạo 5 cờ đúng mã, 5 ca đúng tạo 0 cờ.
- Lô `CAB-B01` không có đáp án công khai, nên không thể khẳng định recall/precision thực hoặc điểm script của lô chấm chỉ từ lượt kiểm này.
- Lượt hai chưa xem toàn bộ clip theo thời gian thực; các frame/video đã xem là mẫu đại diện cho các ca cụ thể. Việc sửa ranh giới sự kiện vẫn cần rà toàn đoạn liên quan.

### 4. Kiểm chéo và quyết định lô

- Tôi đã bàn giao bộ đối chiếu cho reviewer Nguyễn Hải Đăng; reviewer chốt `HOLD` cho CAB-B01 tại `ket-qua/quyet_dinh_lo.md`.
- Người phụ trách từng phần đã xác nhận bằng chứng phạm vi: Quân xác nhận DMS, Linh xác nhận OMS, Thái xác nhận hồ sơ.
- Trạng thái xác nhận cá nhân được lưu trong `report/team/xac_nhan_nhom.json` ngày 09/12/2026; không commit/push theo yêu cầu hiện tại.

## Điều rút ra

- **Cờ cần kiểm tay — phân biệt issue với nguyên nhân sửa:** không nên chỉ giữ hoặc xóa một dòng cờ. Với I-041, sửa điểm mắt thay vì đổi nhãn; với I-050, sửa thuộc tính che thay vì vẽ mặt nạ; với I-051, sửa ghế thay vì tạo mask mới.
- **Lỗi có thể bỏ lọt:** lượt đối chiếu số liệu không thay thế test bộ phát hiện mới. Mẫu ngoài cờ có thể còn lỗi, đặc biệt khi thiếu box `person`, dây che khuất hoặc ranh giới ghế theo hông/chân thay vì theo đầu.
- **Giới hạn trình bày:** report tái tạo và file issue là bằng chứng kỹ thuật; recall/precision của CAB-B01 không được suy ra từ số cờ nếu chưa có bản trả lời chuẩn và khớp cờ theo rubric.

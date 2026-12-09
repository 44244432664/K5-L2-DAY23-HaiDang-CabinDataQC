# Kết quả QC — HaiDang

Hồ sơ nhóm HaiDang hoàn thành theo phân công trong `TEAM.md`. Quân phụ trách DMS, Linh phụ trách OMS, Thái phụ trách hồ sơ, Hưng kiểm chéo và Hải Đăng chốt quyết định. Người dùng đã xác nhận tất cả thành viên rà soát và đồng ý báo cáo cùng Ô 5 ngày 09/12/2026. Chi tiết hỗ trợ AI xem `prompt_ai.md`.

## Kết quả đã chạy

| Chỉ số | Bản gốc CAB-L01 | Bản hoàn thiện CAB-L01 |
| --- | --- | --- |
| Số cờ | 30 | 40 |
| Precision bắt buộc | 26,7% | 86,7% |
| Recall bắt buộc | 30,8% | 100% |
| Điểm grader luyện | 0/40 | 40/40 |

CAB-B01: 55 cờ = 26 hồ sơ + 17 DMS + 12 OMS. Có 52 cờ cao và 3 cờ trung bình. `issue_list.csv` chứa 55 dòng đối chiếu, bao phủ đủ 12/12 cờ OMS cao. Không có đáp án CAB-B01 nên không công bố điểm hoặc recall của lô chấm.

Các nhóm quy tắc điểm cộng chưa triển khai. Quyết định kỹ thuật HOLD được ghi trong `quyet_dinh_lo.md`; Hải Đăng xác nhận giữ nguyên HOLD vì lab hôm nay chỉ thực hiện QC tự động và báo cáo. Các chỉnh sửa và điều kiện đánh giá lại được giữ ở mức khuyến nghị sau QC. Biên bản đối chiếu lần hai trong `bien_ban_kiem_cheo.md` và `kiem_cheo.csv` ghi khớp số liệu 55/55 issue và được Hưng kiểm chéo, xác nhận.

## Chạy lại

Dùng Python >= 3.10 trong môi trường của bạn. `-X utf8` tránh lỗi xuất tiếng Việt trên terminal Windows.

```powershell
python -m pip install -r requirements.txt
# OpenCV cần nếu không có FFmpeg đọc video:
python -m pip install opencv-python
python -X utf8 src/kiem_cabin.py luyen/CAB-L01 --out ket-qua/report_CAB-L01.csv
python -X utf8 src/cham_report.py ket-qua/report_CAB-L01.csv luyen/dap_an_CAB-L01.csv
python -X utf8 src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv
python -X utf8 src/tao_bang_chung.py lo/CAB-B01 ket-qua/report_CAB-B01.csv --ngoai-co 1 5 14 25 36
python -X utf8 src/kiem_tra_ban_nop.py
```

`kiem_tra_ban_nop.py` chạy tests, tạo lại hai report trong thư mục tạm, đối chiếu đủ 7 cột, kiểm mục tiêu luyện, issue, ảnh, thành viên và dữ liệu nguồn không đổi. Lưu kết quả vào `validation.json` và `tests.txt`; không tạo chữ ký hay tự kết luận thay người kiểm.

## Các tệp để xem

- `report_CAB-B01.csv`: đầu ra checker hiện tại; không sửa tay.
- `issue_list.csv`: kết luận đối chiếu bảng/ảnh, hướng sửa và người phụ trách; đã được nhóm rà soát và Hưng kiểm chéo.
- `issue/`: ảnh overlay cho các cờ và 5 mẫu ngoài cờ, biểu đồ EAR, hai ảnh cắt gốc để phân biệt mắt mở/nhắm.
- `kiem_ngoai_co.csv`: OMS 1, 5, 14, 25, 36. Hải Đăng xác nhận ảnh 36 cần annotation `person` với `age=child` cho trẻ trong `child_seat ann=237`; khuyến nghị bổ sung sau QC, chưa sửa nhãn lab. Mẫu chọn chủ đích không đại diện thống kê toàn lô. Kết luận reviewer này cập nhật trạng thái ứng viên trong các báo cáo cá nhân đã lập trước đó.
- `report_CAB-L01.csv`, `cham_CAB-L01.txt`: kết quả luyện cuối cùng.
- `report_CAB-L01_baseline.csv`, `cham_CAB-L01_baseline.txt`: chạy lại bốn checker cơ bản từ bản khởi đầu để so trước/sau.
- `prompt_ai.md`, `ai_test_results.csv`: đặc tả AI và kết quả 5 ca sai, 5 ca đúng. Tests chạy lại các ca bằng hàm thực tế.
- `validation.json`, `tests.txt`: kiểm tra kỹ thuật cuối cùng; danh sách việc cần người xác nhận nằm trong `manual_pending`.
- `bien_ban_kiem_cheo.md`, `kiem_cheo.csv`: lượt đối chiếu thứ hai phục vụ Hưng kiểm chéo; có thể tái tạo số liệu bằng `python -X utf8 src/doi_chieu_doc_lap.py`.
- `quyet_dinh_lo.md`: quyết định kỹ thuật HOLD soạn cho Hải Đăng, căn cứ, người phụ trách và điều kiện gỡ Hold.

Năm Ô 5 đã điền ở `local/`, mỗi thành viên đã đồng ý 6 điểm tự chấm 2/3 theo xác nhận của người dùng. Các buổi thiếu minh chứng cá nhân không được suy thành đã hoàn thành. Không công khai Ô 5. **Không commit hoặc push theo yêu cầu hiện tại.**

Sau khi sửa checker, cần chạy lại report và đối chiếu lại issue/báo cáo; script xuất ảnh không tự thay kết luận. Giữ nguyên dữ liệu lab. Các thao tác sửa nhãn/hồ sơ trong issue là đề xuất cho bản dữ liệu được duyệt, chưa áp dụng lên đầu vào bài học.

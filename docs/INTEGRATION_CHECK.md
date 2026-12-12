# Kiểm tra sau tích hợp VinCoffee — Người 2

Ngày 12/12/2026, nhánh `feat/vincoffee-tuning-architecture` nhận cập nhật `origin/main`
tại `8a4968a`, gồm bài Người 1 và Người 3. Giữ hồ sơ của cả ba thành viên.

## Nội dung đã nhận và kiểm chứng

| Phần | Kết quả |
| --- | --- |
| FAQ VinCoffee | 16 mục, gồm giờ mở cửa, menu/giá, sinh viên, đặt bàn, ship và chính sách |
| Bộ eval | 20 câu: 16 trong phạm vi, 4 ngoài phạm vi; retrieval local sau tích hợp 100% (20/20) |
| Đánh giá giọng nói | Giữ nguyên báo cáo 20 câu của Người 1 tại `docs/EVALUATION.md`, tham chiếu phiên `279361d5`; file log thô đó không có tại máy Người 2 để tái kiểm chứng độc lập |
| Bonus C của Người 3 | Giữ `TranscriptLatencyObserver`, ghi JSONL và lệnh `voice-agent latency`; unit test đã qua |
| Hồ sơ nhóm | Giữ phần Trần Trọng Đức Tài và ThieuTheNgoc; bổ sung Nguyễn Gia Nam — 2A202603761 |
| Kiểm tra source | 78 test pass, Ruff pass trên cây tích hợp cuối cùng |
| Bộ câu tuning mới | Đã đo 4 profile × 5 câu: 20/20 trả lời đúng, 20 mẫu PCM và observer; xem `tuning/VINCOFFEE_RESULTS.md` |
| Server local | Khởi động lại với key mới và cấu hình concise; kiểm tra `/client/` trả HTTP 200 |

Kiểm tra Grok/tool bằng API thật sau ghép đã đạt 3/3: giờ mở cửa trả 7h–22h30 và hạn
nhận ship trước 22h; ưu đãi sinh viên trả đúng 15% vào thứ Ba/thứ Năm khi xuất trình
thẻ; câu phở bò/bún chả trả `found=false` và từ chối. Đây là kiểm tra văn bản/tool,
không phải đo âm thanh hoặc latency mới. Log cục bộ: `logs/vincoffee-grounding-check.json`.

Đã giải quyết phần trùng Grok/VieNeu giữa các nhánh. Factory dùng dịch vụ Responses HTTP
có sẵn trong Pipecat 1.18 và adapter VieNeu PCM streaming tại `vieneu.py`, giữ tool calling,
sample rate 24 kHz và lỗi an toàn. Các test từ Người 1 vẫn kiểm tra endpoint, model, voice
và payload tool; cập nhật theo service đã hợp nhất thay vì tên lớp nội bộ adapter cũ.
Giữ nguyên observer/CLI latency của Người 3; không ghi đè bằng bộ đo client của Người 2.

## Key mới và kết quả tuning

Gia Nam đã thay key VieNeu. Synthesis thực trả HTTP 200; vòng 22:35–22:43 ngày
12/12/2026 hoàn tất 20 lượt, không gặp 429. Cấu hình chọn `concise`: VAD 0.2s /
150 token, PCM client trung bình 5.396s, observer trung bình 5.113s, đúng 5/5.
Bảng mới: `docs/tuning/VINCOFFEE_RESULTS.md`; CSV: `docs/tuning/measurements-vincoffee.csv`.
Số đo KB mẫu cũ giữ riêng, không trộn với VinCoffee.

## Vòng tuning VinCoffee đã hoàn tất

Bốn câu trong tài liệu và một câu ngoài phạm vi, cùng audio đầu vào cho mỗi profile:

1. Mấy giờ quán mở cửa với đóng cửa vậy?
2. Ở đây có món gì ngon bán chạy nhất?
3. Sinh viên có được giảm giá không bạn?
4. Nhóm sáu người muốn đặt bàn họp nhóm trước được không?
5. Giá vàng hôm nay bao nhiêu tiền một lượng? (phải từ chối)

Script thêm yêu cầu trả lời một câu; cùng năm PCM được dùng lại trên bốn profile.
Chạy lại lệnh dưới sẽ gọi API thật và tiêu thụ quota.

```powershell
.\.venv\Scripts\python.exe scripts/benchmark_voice.py --question-set vincoffee
```

Kết quả từng lượt bao gồm latency PCM tại client và danh sách `observer_latencies_s`
do observer Người 3 ghi. Hai số có mốc đo khác nhau, không thay thế hoặc gộp làm một.
Đã đối chiếu cả 20 câu trả lời với KB; chưa kiểm tra micro hoặc barge-in trực tiếp.

## Bài nộp

`submission-check` hiện chỉ báo thiếu link video Google Drive. Điều này không tự chứng minh
đã đủ bằng chứng tuning VinCoffee hoặc video barge-in. Chưa tạo video, chưa upload và
không điền link giả. Kịch bản có đáp án đối chiếu KB đã cập nhật trong `report/README.md`.

## Cập nhật video sau bàn giao — 12/12/2026

Gia Nam đã quay và upload `Video demo.mp4` (111,49 giây), link trực tiếp trong
`report/README.md`. Đã xác nhận quyền bất kỳ ai có liên kết đều xem được; Drive còn
xử lý video tại lúc kiểm tra. Chưa xác nhận nội dung/ngắt lời hoặc chất lượng hai nguồn
tiếng; các mục “chưa quay/chưa upload” phía trên mô tả trạng thái trước cập nhật này.

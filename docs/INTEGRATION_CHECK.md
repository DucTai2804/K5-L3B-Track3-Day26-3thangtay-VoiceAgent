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
| Bộ câu tuning mới | Preflight offline: 4/4 câu trong KB tìm thấy, câu ngoài phạm vi không tìm thấy; chưa đo TTS/latency mới |
| Server local | Đã khởi động với KB mới, `/client/` trả HTTP 200; chưa mở phiên TTS mới vì quota |

Kiểm tra Grok/tool bằng API thật sau ghép đã đạt 3/3: giờ mở cửa trả 7h–22h30 và hạn
nhận ship trước 22h; ưu đãi sinh viên trả đúng 15% vào thứ Ba/thứ Năm khi xuất trình
thẻ; câu phở bò/bún chả trả `found=false` và từ chối. Đây là kiểm tra văn bản/tool,
không phải đo âm thanh hoặc latency mới. Log cục bộ: `logs/vincoffee-grounding-check.json`.

Đã giải quyết phần trùng Grok/VieNeu giữa các nhánh. Factory dùng dịch vụ Responses HTTP
có sẵn trong Pipecat 1.18 và adapter VieNeu PCM streaming tại `vieneu.py`, giữ tool calling,
sample rate 24 kHz và lỗi an toàn. Các test từ Người 1 vẫn kiểm tra endpoint, model, voice
và payload tool; cập nhật theo service đã hợp nhất thay vì tên lớp nội bộ adapter cũ.
Giữ nguyên observer/CLI latency của Người 3; không ghi đè bằng bộ đo client của Người 2.

## Điều kiện để đo lại

Key VieNeu tại máy Người 2 chưa được thay từ phiên chiều 12/12, vốn đã bị chặn ở giới hạn
50 API call/ngày. GET balance hiện trả HTTP 200 và còn token, nhưng token còn lại không
chứng minh còn lượt synthesis; không coi balance pass là TTS pass và không gọi lại vòng
benchmark hàng chục lượt khi chưa có điều kiện TTS phù hợp.
Gia Nam đã xác nhận key/gói chưa đổi, nên giữ trạng thái chờ reset, không thử TTS thêm.

Số đo cũ `docs/tuning/RESULTS.md`/`measurements.csv` chỉ áp dụng KB mẫu có SHA đã ghi.
Không dùng chúng làm kết quả tuning VinCoffee. VAD 0.6s là cấu hình đề xuất để thử lại,
chưa khẳng định tối ưu cho KB mới.

## Vòng tuning VinCoffee đã chuẩn bị

Bốn câu trong tài liệu và một câu ngoài phạm vi, cùng audio đầu vào cho mỗi profile:

1. Mấy giờ quán mở cửa với đóng cửa vậy?
2. Ở đây có món gì ngon bán chạy nhất?
3. Sinh viên có được giảm giá không bạn?
4. Nhóm sáu người muốn đặt bàn họp nhóm trước được không?
5. Giá vàng hôm nay bao nhiêu tiền một lượng? (phải từ chối)

Script thêm yêu cầu trả lời một câu để giữ nhất quán với vòng trước. Chỉ chạy khi quota
TTS đã mở lại hoặc có quyền API hợp lệ khác. Với trial cũ, mốc reset ngày là 00:00 ngày
13/12/2026 (GMT+7), nếu trial vẫn còn hiệu lực.

```powershell
.\.venv\Scripts\python.exe scripts/benchmark_voice.py --question-set vincoffee
```

Kết quả từng lượt bao gồm latency PCM tại client và danh sách `observer_latencies_s`
do observer Người 3 ghi. Hai số có mốc đo khác nhau, không thay thế hoặc gộp làm một.
Đối chiếu câu trả lời với KB mới trước khi điền độ đúng và chốt cấu hình/video.

## Bài nộp

`submission-check` hiện chỉ báo thiếu link video Google Drive. Điều này không tự chứng minh
đã đủ bằng chứng tuning VinCoffee hoặc video barge-in. Chưa tạo video, chưa upload và
không điền link giả. Kịch bản có đáp án đối chiếu KB đã cập nhật trong `report/README.md`.

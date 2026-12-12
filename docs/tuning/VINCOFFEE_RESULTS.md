# Tuning VinCoffee — Nguyễn Gia Nam, 12/12/2026

## Kết quả và cấu hình chọn

Đã chạy **4 cấu hình × 5 câu = 20 lượt** bằng âm thanh tổng hợp qua WebRTC và các
API thật, trên KB VinCoffee 16 mục. Tất cả có âm thanh trả về và một mẫu latency
observer tương ứng; không có lỗi 429 trong vòng này.

| Profile | VAD (s) | Max tokens | PCM client TB (s) | PCM client trung vị (s) | PCM client p90 (s) | Observer TB (s) | Observer p90 (s) | Đúng / tổng | Câu bị tách lượt | Bot phát tiếng sớm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- | ---: |
| baseline | 0.2 | 300 | 6.286 | 6.656 | 7.122 | 5.992 | 6.814 | 5/5 | 5/5 | 0 |
| vad-balanced | 0.6 | 300 | 6.865 | 6.716 | 8.371 | 6.561 | 8.026 | 5/5 | 0/5 | 0 |
| vad-patient | 1.0 | 300 | 7.221 | 6.915 | 8.498 | 6.922 | 8.167 | 5/5 | 0/5 | 0 |
| **concise** | **0.2** | **150** | **5.396** | **5.399** | **5.637** | **5.113** | **5.374** | **5/5** | **5/5** | **0** |

Chọn **`concise`: VAD_STOP_SECS=0.2, LLM_MAX_TOKENS=150** cho các câu FAQ ngắn
của bộ thử này. Độ đúng giữ 5/5, không có câu trả lời bị cắt cụt trong các bản ghi đã
đối chiếu, trung bình PCM client thấp hơn baseline khoảng **14,2%** (0.890s).
Đây là chênh lệch quan sát trong một lần chạy, chưa chứng minh giảm token là nguyên
nhân duy nhất hoặc đảm bảo mọi hội thoại đều nhanh hơn.

VAD 0.6s/1.0s gom câu hỏi và yêu cầu trả lời ngắn thành một lượt, nhưng chậm hơn trong
lần chạy mới; không dùng kết luận từ KB mẫu để nói chúng nhanh hơn trên VinCoffee.
Đổi lại, `concise` vẫn tách mỗi câu thành hai lượt STT. Không thấy bot phát tiếng chen
trước cuối câu, nhưng đây chưa phải kiểm tra barge-in hoặc độ thoải mái khi người thật
ngập ngừng. Nếu ưu tiên chờ người nói, profile 0.6s/300 token là lựa chọn đã đo riêng;
chưa đo tổ hợp 0.6s/150 token nên không ghép hai thay đổi rồi gán số đo cho nó.

## Phương pháp và độ đúng

Năm câu được tổng hợp một lần bằng VieNeu `dang-quan` rồi phát cùng PCM cho mỗi profile:

1. Mấy giờ quán mở cửa với đóng cửa vậy?
2. Ở đây có món gì ngon bán chạy nhất?
3. Sinh viên có được giảm giá không bạn?
4. Nhóm sáu người muốn đặt bàn họp nhóm trước được không?
5. Giá vàng hôm nay bao nhiêu tiền một lượng? (ngoài phạm vi)

Mỗi câu thêm “Trả lời một câu thôi.”. Một phiên mới/profile, cùng thứ tự câu, chỉ đổi
một tham số so với baseline. Lời chào không tính vào bảng. Độ đúng do trợ lý đối chiếu
các câu trả lời ghi được với FAQ: giờ 7h–22h30, menu/giá 45k/49k/55k, sinh viên 15%
thứ Ba/thứ Năm khi xuất trình thẻ, đặt bàn miễn phí từ 4 người, câu giá vàng bị từ chối.
Mỗi profile đúng 4/4 câu trong phạm vi và từ chối đúng 1/1 câu ngoài phạm vi.

- **PCM client:** từ mẫu PCM input cuối có biên độ tuyệt đối >400 đến frame PCM bot
  đầu tiên nhận tại client aiortc vượt cùng ngưỡng. Dùng một đồng hồ monotonic; input
  mono 24 kHz, frame 20ms. Có jitter buffer/giải mã, không đo loa vật lý.
- **Observer:** các dòng `role=latency` do `TranscriptLatencyObserver` của Người 3
  ghi từ cơ chế `UserBotLatencyObserver` của Pipecat. Không thay bằng TTFB riêng service.
- Trung bình chỉ tính mẫu thực; p90 là **nearest-rank**. Với n=5 mỗi profile, p90 bằng
  giá trị lớn nhất. Không gộp hai loại metric hoặc gộp bộ câu khác nhau thành một mean.

Giới hạn: một lần chạy/câu, thứ tự profile cố định, mạng/provider/cache biến động;
không đo micro, tiếng vọng, cảm nhận giọng đọc hoặc ngắt lời trực tiếp. Bộ 5 câu này
không thay thế toàn bộ 20 câu đánh giá giọng nói của Người 1.

## Bằng chứng và tái lập

- Thời gian: khoảng **22:35–22:43 ngày 12/12/2026 (GMT+7)**.
- Git: `69d374dbf01c06d3f32a06c8dec6aa0b97f171da`, working tree sạch lúc bắt đầu.
- KB SHA256: `6f169ee8379a4cbe9a3a704a335d1e1c4cd26a010e76eff3d27d65f2b58a5043`.
- Python 3.12.16, Pipecat 1.18.0, Windows 11 build 26300; CPU Intel Family 6 Model 140,
  8 luồng. WebRTC local, các provider đi qua Internet; không đo băng thông/ISP.
- Grok nhãn `grok-4.7` qua Responses HTTP; Deepgram Nova-3 `vi`; VieNeu V4 `dang-quan`,
  speed 1.0; temperature 0.3, KB top-k 3/min-score 0.2, VAD confidence 0.7, interruptions true.
- CSV số đo từng lượt, không có key/transcript thô: [measurements-vincoffee.csv](measurements-vincoffee.csv).
- Raw tại máy: `logs/benchmark-20261212-153540/`, transcript lần lượt `9ee766d9`,
  `c9897fa8`, `5c88f26a`, `06f56ceb`. Không commit log đầy đủ hoặc audio.
- Trước vòng này, một lần khởi tạo thiếu `TTS_PROVIDER` bị dừng trước khi đo; đã thêm
  lại `TTS_PROVIDER=vieneu`. Lần thử key mới trả HTTP 200; không loại mẫu latency hợp lệ nào.

```powershell
.\.venv\Scripts\python.exe scripts/benchmark_voice.py --question-set vincoffee
# Tong hop cac mau observer da loc dung nam cau cua profile concise:
.\.venv\Scripts\python.exe -m voice_agent.cli latency logs/benchmark-20261212-153540/observer-concise.jsonl
```

Lệnh tổng hợp đã trả 5 lượt, trung bình 5.11s và p90 5.37s, khớp số làm tròn trong bảng.
Các file `observer-*.jsonl` là bản sao có chỉ rõ câu hỏi/nguồn từ các mẫu thực dùng trong
benchmark, không phải hội thoại hoặc số liệu tự tạo. Vòng KB mẫu cũ giữ riêng ở `RESULTS.md`.

## Việc còn lại

Quay video màn hình có tiếng 1–2 phút trên app thật, gồm trả lời đúng, từ chối và ngắt
lời; upload Drive và điền link trong `report/README.md`. Bảng đánh giá giọng nói 20 câu
cũ của Người 1 dùng cấu hình trước tuning; cần xác nhận lại các câu dài nếu giới hạn
150 token làm thiếu ý trong lần kiểm tra micro/video sau đó.

## Cập nhật video sau bàn giao — 12/12/2026

Gia Nam đã quay và upload `Video demo.mp4` (111,49 giây), link trực tiếp trong
`report/README.md`. Đã xác nhận quyền bất kỳ ai có liên kết đều xem được; Drive còn
xử lý video tại lúc kiểm tra. Chưa xác nhận nội dung/ngắt lời hoặc chất lượng hai nguồn
tiếng; các mục “chưa quay/chưa upload” phía trên mô tả trạng thái trước cập nhật này.

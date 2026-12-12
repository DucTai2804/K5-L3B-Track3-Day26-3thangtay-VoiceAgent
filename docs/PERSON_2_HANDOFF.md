# Bàn giao Người 2 — Nguyễn Gia Nam, 2A202603761

Nhóm **3thangtay**, lớp **L3B**. Nhánh: `feat/vincoffee-tuning-architecture`, tách từ
`main` tại `be38cfc4901bca15b9bd3ad9a0d1d16305b1f93d`.
Commit tích hợp dịch vụ: `59fb1dd` — Responses gateway, VieNeu streaming TTS,
kiểm tra provider và sửa UTF-8 Windows. Tài liệu/benchmark/hồ sơ Người 2 nằm trong
commit riêng sau đó để nhóm dễ rà soát khi ghép nhánh.
Đã cập nhật từ `origin/main` tại `8a4968a`: KB/eval VinCoffee của Người 1 và observer
latency của Người 3. Chi tiết kiểm chứng mới ở `docs/INTEGRATION_CHECK.md`.

## Đã hoàn thiện

| Phần | Sản phẩm và bằng chứng |
| --- | --- |
| Kết nối dịch vụ | Deepgram Nova-3 STT, Grok gateway qua Responses HTTP, VieNeu V4 TTS; kiểm tra API và WebRTC thật đã qua trước khi hết quota |
| Tuning | Ba profile trên KB mẫu, mỗi profile cùng năm câu tổng hợp; thêm một lượt 150 token; CSV lịch sử tại `docs/tuning/measurements.csv`. Bộ câu VinCoffee đã chuẩn bị, chưa đo lại |
| Kiến trúc | `ARCHITECTURE.md`, khớp source và nêu rõ các hành vi chưa kiểm chứng |
| Cấu hình đề xuất | VAD 0.6s, confidence 0.7, max tokens 300, interruptions true; cần xác minh lại trên VinCoffee. Template không có secret tại `configs/tuning/vincoffee.env.example` |
| Tái lập | `scripts/Start-Tuning.ps1`, `scripts/benchmark_voice.py`, `docs/TUNING_RUNBOOK.md` |
| Hồ sơ Người 2 | Mục cá nhân trong `TEAM.md`, khai báo Codex trong `report/README.md` |
| Chuẩn bị video | Kịch bản 1–2 phút và các tình huống trong `report/README.md`; chưa có video/link |

Kết quả đo: baseline 7.081s, VAD 0.6s 6.315s, VAD 1.0s 6.197s. Cả ba đạt 5/5 về
nội dung trong bộ thử; VAD 0.6s/1.0s không tách đôi câu như baseline. Các số này là
latency tới PCM nhận tại client aiortc, không phải phép đo loa hoặc micro thật.
Xem giới hạn, phương pháp và quyết định chọn cấu hình trong `docs/tuning/RESULTS.md`.

## Chỗ cần phối hợp khi ghép nhánh

- Người 1 sở hữu `knowledge/faq.md`, `eval/questions.json`, `docs/EVALUATION.md`.
  Đã nhận nguyên bộ 16 mục/20 câu và báo cáo giọng nói từ `main`, không ghi đè bằng KB mẫu.
- Người 3 có thể cũng sửa `src/voice_agent/*`, `tests/*`, `TEAM.md`, `report/README.md`.
  Phần Người 2 sửa source để kết nối bộ API thực tế sau khi gateway từ chối Chat Completions;
  giữ cả adapter này và tính năng nâng cao của Người 3 khi xử lý conflict.
- Mỗi thành viên giữ `.env` riêng; `.env` và `logs/` không thuộc commit. Template mới
  không chứa quyền API. Không chia sẻ key trong PR/chat hoặc đưa audio/video vào Git.
- Giữ các mục cá nhân Tài/Ngọc từ `main` cùng mục Gia Nam trên nhánh Người 2.

## Cách chạy trên máy khác

Cài Python 3.12 và dependencies theo README. Nếu chưa có `.env`, có thể copy template
bên dưới; nếu đã có file, đối chiếu và chỉ sửa biến cần thiết để giữ lại key của mình.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
if (-not (Test-Path .env)) { Copy-Item configs/tuning/vincoffee.env.example .env }
# Dien ba API key rieng trong .env truoc khi run.
.\.venv\Scripts\python.exe -m voice_agent.cli check
.\.venv\Scripts\python.exe -m voice_agent.cli run
```

Gateway ở template do bên bán cung cấp; tên `grok-4.7` là nhãn dịch vụ, chưa kiểm chứng
model phía sau. Nếu thay endpoint/model/provider, cần kiểm tra tool calling và đo lại;
không tái sử dụng số đo trên như kết quả của cấu hình khác.

## Những phần còn thiếu để nộp

1. **KB/eval đã nhận:** 16 mục/20 câu, bốn câu ngoài phạm vi, retrieval sau ghép đạt 20/20.
2. **Đánh giá cuối:** giữ báo cáo giọng nói 20 câu của Người 1 trong `docs/EVALUATION.md`;
   Người 2 còn đo lại các profile VinCoffee trước khi kết luận cấu hình cuối cùng.
3. **Quota:** VieNeu trial đã chạm 50 API call trong ngày 12/12/2026. Cấu hình concise
   chưa hoàn tất; không tự retry khi còn giới hạn. Quota ngày mở lại 00:00 ngày 13/12,
   giờ Việt Nam, nếu gói thử vẫn còn hiệu lực. Gia Nam chọn hoàn thiện code/tài liệu trước,
   chưa nâng cấp dịch vụ. Chưa có cách phát tiếng cloud mới với key này trước reset.
4. **Video:** chưa quay/upload Drive. Quay sau khi ghép KB và có quota: đúng tài liệu,
   ngoài phạm vi bị từ chối, ngắt lời. Kịch bản đã có sẵn trong báo cáo.
5. **Tích hợp:** đã ghép local và chạy kiểm tra bên dưới; tiếp theo xác minh GitHub Actions và video
   mở được ở cửa sổ ẩn danh. Mỗi thành viên tự nộp link repo lên LMS.

```powershell
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m voice_agent.cli eval
.\.venv\Scripts\python.exe -m voice_agent.cli submission-check
```

`submission-check` hiện chỉ còn thiếu link video. Không coi code/test xanh hoặc báo cáo
không còn placeholder là bằng chứng đã đo đủ tuning trên domain mới và có video.

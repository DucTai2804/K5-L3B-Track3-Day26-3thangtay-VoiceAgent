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
| Kết nối dịch vụ | Deepgram Nova-3 STT, Grok gateway qua Responses HTTP, VieNeu V4 TTS; key VieNeu mới đã tổng hợp HTTP 200 và chạy đủ 20 lượt WebRTC mới |
| Tuning | Bốn profile × năm câu VinCoffee, 20/20 lượt đúng; số đo tại `docs/tuning/measurements-vincoffee.csv`; lịch sử KB mẫu giữ riêng |
| Kiến trúc | `ARCHITECTURE.md`, khớp source và nêu rõ các hành vi chưa kiểm chứng |
| Cấu hình đề xuất | VAD 0.2s, confidence 0.7, max tokens 150, interruptions true; đã đo trên VinCoffee. Template không có secret tại `configs/tuning/vincoffee.env.example` |
| Tái lập | `scripts/Start-Tuning.ps1`, `scripts/benchmark_voice.py`, `docs/TUNING_RUNBOOK.md` |
| Hồ sơ Người 2 | Mục cá nhân trong `TEAM.md`, khai báo Codex trong `report/README.md` |
| Chuẩn bị video | Kịch bản 1–2 phút và các tình huống trong `report/README.md`; chưa có video/link |

Kết quả VinCoffee: PCM client trung bình baseline 6.286s, VAD 0.6s 6.865s, VAD 1.0s
7.221s, concise 5.396s. Mỗi profile đúng 5/5; concise có observer trung bình 5.113s.
Đây là âm thanh tổng hợp qua WebRTC, không phải phép đo micro/loa thật. Chi tiết và giới hạn
ở `docs/tuning/VINCOFFEE_RESULTS.md`.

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
2. **Đánh giá cuối:** giữ báo cáo 20 câu giọng nói của Người 1 ở cấu hình trước tuning;
   vòng tuning VinCoffee mới đã hoàn tất 4 × 5 câu, không thay thế kiểm tra micro đủ bộ.
3. **Dịch vụ:** key VieNeu mới hoạt động, không gặp lỗi quota trong vòng mới.
4. **Video:** chưa quay/upload Drive. Quay trên app với cấu hình đã chọn: đúng tài liệu,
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
không còn placeholder là bằng chứng đã có video. Tuning tổng hợp đã có bảng đo riêng.

## Cập nhật video sau bàn giao — 12/12/2026

Gia Nam đã quay và upload `Video demo.mp4` (111,49 giây), link trực tiếp trong
`report/README.md`. Đã xác nhận quyền bất kỳ ai có liên kết đều xem được; Drive còn
xử lý video tại lúc kiểm tra. Chưa xác nhận nội dung/ngắt lời hoặc chất lượng hai nguồn
tiếng; các mục “chưa quay/chưa upload” phía trên mô tả trạng thái trước cập nhật này.

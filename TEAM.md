# Thông tin nhóm

Chỉ điền file này nếu **làm nhóm (2–3 người)**. Làm cá nhân thì không cần điền.

Tên nhóm: 3thangtay
Lớp (L3A / L3B): L3B

## Thành viên

| STT | Họ tên | MSSV | Vai trò | Phần việc chính |
| --- | --- | --- | --- | --- |
| 1 | Trần Trọng Đức Tài | 2A202603732 | Trưởng nhóm | Knowledge base VinCoffee, bộ eval, tích hợp VieNeu/Responses API, đánh giá E2E giọng nói |
| 2 | Nguyễn Gia Nam | 2A202603761 | Tuning & Architecture | Baseline, tuning, kiến trúc và demo |
| 3 | ThieuTheNgoc | 2A202603788 | Advanced, Code & CI | Đo latency tự động, unit test, chất lượng repo/CI |

## Phần cá nhân

Mỗi thành viên tạo một mục riêng, đổi tiêu đề `HoVaTen-MSSV` thành họ tên không dấu và MSSV của
mình, rồi tự viết.

## ThieuTheNgoc-2A202603788

- Phần việc đã làm: Triển khai Bài C đo latency tự động; thêm unit test, cập nhật hướng dẫn dùng lệnh latency và khai báo AI. Key VieNeu mới được xác nhận hợp lệ; một lượt TTS thử nghiệm trả audio với TTFB 1.562 giây. Chưa có mẫu latency end-to-end trong lần chạy mới vì microphone thu tiếng nói nền liên tục trước khi bot trả lời.
- Commit / file chính: Nhánh `feat/advanced-ci`; `src/voice_agent/bot.py`, `src/voice_agent/latency.py`, `src/voice_agent/cli.py`, `tests/test_latency.py`.
- Điều học được: Cách dùng Pipecat observer theo dõi lượt nói, ghi latency vào transcript JSONL và tổng hợp trung bình/p90; cần phân biệt TTFB riêng TTS với độ trễ toàn lượt.

## TranTrongDucTai-2A202603732

- Phần việc đã làm:
  - Chọn domain quán cà phê **VinCoffee** và viết `knowledge/faq.md` (16 mục, tối ưu từ khóa heading).
  - Viết bộ đánh giá `eval/questions.json` (20 câu: 16 trong phạm vi, 4 ngoài phạm vi) đạt retrieval offline `100% (20/20)`.
  - Tích hợp `TTS_PROVIDER=vieneu` và `LLM_API=responses` (kèm unit test) để chạy được với Deepgram + Grok gateway + VieNeu.
  - Chạy hỏi đáp bằng giọng nói đủ 20 câu và tổng hợp kết quả, phân tích lỗi vào `docs/EVALUATION.md`.
- Commit / file chính: `e129b10` (`knowledge/faq.md`, `eval/questions.json`, `docs/EVALUATION.md`, `src/voice_agent/config.py`, `src/voice_agent/services.py`, `src/voice_agent/cli.py`, `tests/test_config.py`, `tests/test_pipeline.py`)
- Điều học được: Cách thiết kế pipeline voice agent thời gian thực (VAD → STT → LLM + tool calling → TTS), cách tối ưu heading để tăng độ chính xác retrieval và xử lý tương thích giữa các provider/gateway API.

## NguyenGiaNam-2A202603761

- Phần việc đã làm: chạy baseline và kiểm tra kết nối Deepgram/Grok/VieNeu; bổ sung
  Responses HTTP cho gateway Grok, adapter VieNeu PCM streaming và sửa lỗi UTF-8 khi
  khởi động Pipecat trên Windows; dựng bộ đo WebRTC, so sánh bốn cấu hình × năm câu VinCoffee,
  chọn VAD 0.2s/150 token; viết tài liệu kiến trúc, số đo và kịch bản video.
- Commit / file chính: nhánh `feat/vincoffee-tuning-architecture`; commit tích hợp dịch vụ
  `59fb1dd` (Responses gateway + VieNeu TTS);
  `ARCHITECTURE.md`, `docs/tuning/VINCOFFEE_RESULTS.md`, `docs/tuning/measurements-vincoffee.csv`,
  `docs/TUNING_RUNBOOK.md`, `scripts/benchmark_voice.py`, `scripts/Start-Tuning.ps1`,
  `src/voice_agent/vieneu.py`, phần cấu hình/service/CLI và test tích hợp liên quan.
- Điều học được: phân biệt STT/LLM/TTS và giao thức Chat Completions/Responses;
  không thay latency hội thoại bằng tổng TTFB; ảnh hưởng của VAD đến phân đoạn lượt nói;
  cách kiểm chứng grounding qua tool; xử lý đúng sample rate và giới hạn quota dịch vụ.
- Trạng thái còn lại: đã nhận KB VinCoffee/observer từ `main`, thay key VieNeu và hoàn tất
  20/20 lượt tuning; đã quay/upload video 111,49 giây, link tại `report/README.md`;
  còn kiểm tra phát lại Drive và xác nhận nội dung demo/ngắt lời. Đã kiểm tra retrieval VinCoffee 20/20 và ba lượt Grok/tool bằng API thật.
  Chưa khai báo đã hoàn thành đánh giá micro đầy đủ hoặc xác minh nội dung video.

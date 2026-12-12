# Thông tin nhóm

Chỉ điền file này nếu **làm nhóm (2–3 người)**. Làm cá nhân thì không cần điền.

Tên nhóm: 3thangtay
Lớp (L3A / L3B): L3B

## Thành viên

| STT | Họ tên | MSSV | Vai trò | Phần việc chính |
| --- | --- | --- | --- | --- |
| 1 | | | Trưởng nhóm | |
| 2 | Nguyễn Gia Nam | 2A202603761 | Tuning & Architecture | Baseline, tích hợp dịch vụ để đo, tuning, kiến trúc và chuẩn bị demo |
| 3 | | | Thành viên | |

## Phần cá nhân

Mỗi thành viên tạo một mục riêng, đổi tiêu đề `HoVaTen-MSSV` thành họ tên không dấu và MSSV của
mình, rồi tự viết.

## HoVaTen-MSSV

- Phần việc đã làm:
- Commit / file chính:
- Điều học được:

## NguyenGiaNam-2A202603761

- Phần việc đã làm: chạy baseline và kiểm tra kết nối Deepgram/Grok/VieNeu; bổ sung
  Responses HTTP cho gateway Grok, adapter VieNeu PCM streaming và sửa lỗi UTF-8 khi
  khởi động Pipecat trên Windows; dựng bộ đo WebRTC, so sánh ba cấu hình đủ năm câu,
  chọn VAD 0.6s/300 token; viết tài liệu kiến trúc, số đo và kịch bản video.
- Commit / file chính: nhánh `feat/vincoffee-tuning-architecture`; commit tích hợp dịch vụ
  `59fb1dd` (Responses gateway + VieNeu TTS);
  `ARCHITECTURE.md`, `docs/tuning/RESULTS.md`, `docs/tuning/measurements.csv`,
  `docs/TUNING_RUNBOOK.md`, `scripts/benchmark_voice.py`, `scripts/Start-Tuning.ps1`,
  `src/voice_agent/vieneu.py`, phần cấu hình/service/CLI và test tích hợp liên quan.
- Điều học được: phân biệt STT/LLM/TTS và giao thức Chat Completions/Responses;
  không thay latency hội thoại bằng tổng TTFB; ảnh hưởng của VAD đến phân đoạn lượt nói;
  cách kiểm chứng grounding qua tool; xử lý đúng sample rate và giới hạn quota dịch vụ.
- Trạng thái còn lại: profile 150 token mới hoàn tất một câu, bị quota VieNeu 429;
  cần đo lại khi có KB VinCoffee của Người 1 và quay/upload video demo sau khi có quota.
  Không khai báo đã hoàn thành đánh giá micro đầy đủ hoặc video.

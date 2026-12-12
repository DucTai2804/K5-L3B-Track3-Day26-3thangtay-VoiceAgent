# Thông tin nhóm

Chỉ điền file này nếu **làm nhóm (2–3 người)**. Làm cá nhân thì không cần điền.

Tên nhóm: 3thangtay
Lớp (L3A / L3B): L3B

## Thành viên

| STT | Họ tên | MSSV | Vai trò | Phần việc chính |
| --- | --- | --- | --- | --- |
| 1 | Trần Trọng Đức Tài | 2A202603732 | Trưởng nhóm | Knowledge base VinCoffee, bộ eval, tích hợp VieNeu/Responses API, đánh giá E2E giọng nói |
| 2 | | | Thành viên | |
| 3 | | | Thành viên | |

## Phần cá nhân

Mỗi thành viên tạo một mục riêng, đổi tiêu đề `HoVaTen-MSSV` thành họ tên không dấu và MSSV của
mình, rồi tự viết.

## TranTrongDucTai-2A202603732

- Phần việc đã làm:
  - Chọn domain quán cà phê **VinCoffee** và viết `knowledge/faq.md` (16 mục, tối ưu từ khóa heading).
  - Viết bộ đánh giá `eval/questions.json` (20 câu: 16 trong phạm vi, 4 ngoài phạm vi) đạt retrieval offline `100% (20/20)`.
  - Tích hợp `TTS_PROVIDER=vieneu` và `LLM_API=responses` (kèm unit test) để chạy được với Deepgram + Grok gateway + VieNeu.
  - Chạy hỏi đáp bằng giọng nói đủ 20 câu và tổng hợp kết quả, phân tích lỗi vào `docs/EVALUATION.md`.
- Commit / file chính: `e129b10` (`knowledge/faq.md`, `eval/questions.json`, `docs/EVALUATION.md`, `src/voice_agent/config.py`, `src/voice_agent/services.py`, `src/voice_agent/cli.py`, `tests/test_config.py`, `tests/test_pipeline.py`)
- Điều học được: Cách thiết kế pipeline voice agent thời gian thực (VAD → STT → LLM + tool calling → TTS), cách tối ưu heading để tăng độ chính xác retrieval và xử lý tương thích giữa các provider/gateway API.

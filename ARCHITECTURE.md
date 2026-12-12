# Voice Agent Architecture Record

Tài liệu ghi các quyết định kiểm chứng được từ source và lần chạy ngày 12/12/2026. Không ghi API key.

## 1. System overview

VinCoffee voice agent hỗ trợ khách hỏi giờ mở cửa, chi nhánh, menu, giá, tiện ích, giao hàng,
thanh toán và chính sách quán. Pipeline dùng microphone trình duyệt qua WebRTC, Silero VAD,
Deepgram STT, Grok qua gateway tương thích OpenAI, tool `search_knowledge`, VieNeu TTS và ghi
transcript JSONL trong `logs/`.

```text
Mic → WebRTC → Silero VAD → Deepgram STT → LLM ↔ search_knowledge
Loa ← WebRTC ← VieNeu TTS ←────────────── LLM
                         └─ transcript + latency JSONL
```

## 2. Thành phần và cấu hình chốt

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | Deepgram `nova-3` | Ngôn ngữ vi | Nhận tiếng Việt; online check xác nhận key hợp lệ. |
| LLM | Grok `grok-4.7` qua gateway OpenAI-compatible, Responses API | temperature 0.3, max tokens 300 | Đã chạy cùng tool calling trong đánh giá giọng nói của nhóm. |
| TTS | VieNeu `vieneu-v4`, voice `dang-quan` | speed 1.0 | Một request thử nghiệm với key mới trả HTTP 200 và audio PCM. |
| VAD / turn-taking | Silero VAD | stop_secs 0.2, confidence 0.7, interruptions bật | Phản hồi nhanh và cho phép barge-in; ngưỡng ngắn có thể tách câu khi người nói ngập ngừng. |
| Knowledge base | `knowledge/faq.md`, 16 mục VinCoffee | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | Tìm kiếm từ khóa unigram/bigram có chuẩn hóa dấu tiếng Việt. |

## 3. Grounding và an toàn

- System prompt yêu cầu trả lời bằng tiếng Việt, ngắn gọn, không dùng Markdown và không bịa thông tin.
- Mọi câu hỏi kiến thức phải gọi `search_knowledge`; câu chào/cảm ơn/tạm biệt không cần gọi tool.
- Khi `found=false`, agent xin lỗi vì tài liệu chưa có thông tin rồi gợi ý hỏi chủ đề khác.
- Khi không nghe rõ hoặc câu hỏi mơ hồ, prompt yêu cầu hỏi lại ngắn gọn.
- Transcript lưu text user/assistant và latency; logger của transcript không lưu audio hay API key. Log tool có query tìm kiếm và trạng thái tìm thấy.

## 4. Thí nghiệm tuning

Độ trễ toàn lượt là từ VAD xác nhận người dùng dứt lời đến lúc bot bắt đầu nói. Không có mẫu
toàn lượt hợp lệ trong lần kiểm tra ngày 12/12: microphone thu tiếng nói nền liên tục, làm ngắt
lượt trước khi bot trả lời. Không dùng số TTFB TTS riêng để thay cho latency toàn pipeline.

| # | Cấu hình | Latency toàn lượt | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | --- | --- | --- | --- |
| 0 | Cấu hình `.env` hiện tại: Grok + Deepgram + VieNeu; VAD stop 0.2s | Chưa có mẫu hợp lệ | Không đo trong phiên có kiểm soát | 16/16 trong phạm vi; từ chối đúng 4/4 ngoài phạm vi | Kết quả hội thoại theo `docs/EVALUATION.md`; retrieval offline đạt 20/20. |

Đo riêng VieNeu TTS với key mới: TTFB 1.562 giây, nhận 111,360 byte PCM, tổng request 1.753
giây. Đây là một request đơn lẻ, không phải trung bình hoặc p90 và không gồm STT/LLM/VAD.
Chưa chạy so sánh nhiều cấu hình tuning nên không có số liệu trước/sau để kết luận trade-off.

## 5. Failure policy

| Tình huống | Hành vi / trạng thái | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Xin lỗi, nói chưa có thông tin trong tài liệu; 4/4 câu ngoài phạm vi bị từ chối đúng trong E2E eval. | Có, `docs/EVALUATION.md`. |
| STT nghe sai / câu mơ hồ | Prompt yêu cầu hỏi lại ngắn; E2E eval ghi nhận lỗi STT nhưng không làm sai câu trả lời. | Có trong bộ eval; chưa có test riêng cho câu mơ hồ. |
| Người dùng ngắt lời | `ALLOW_INTERRUPTIONS=true`; pipeline phát interruption và dừng bot khi VAD nhận giọng mới. | Đã thấy sự kiện interruption trong live session; phiên gần nhất không phải phép đo có kiểm soát. |
| Provider lỗi 401/429/timeout | `check --online` báo provider/key; lỗi TTS được chuyển thành ErrorFrame để UI nhận. | Key mới và TTS HTTP 200 đã kiểm tra; chưa kiểm tra 401/timeout với key giả trong live. |
| Người dùng im lặng lâu | Không có follow-up/auto-disconnect riêng; phiên chờ lượt tiếp theo. | Source chưa triển khai idle policy. |

## 6. Reproducibility

- Môi trường kiểm tra: Windows, Python 3.13.13, Pipecat 1.18.0, Chrome và WebRTC.
- Cấu hình provider: Grok `grok-4.7`, Deepgram `nova-3`, VieNeu `vieneu-v4`; secret lấy từ `.env` và không commit.
- Chạy agent: `.venv\\Scripts\\python.exe -m voice_agent.cli run`.
- Chạy retrieval eval: `.venv\\Scripts\\python.exe -m voice_agent.cli eval`.
- Tổng hợp latency: `.venv\\Scripts\\python.exe -m voice_agent.cli latency logs/transcript-*.jsonl`.
- Lần kiểm tra này chưa có transcript latency toàn lượt do không thu được một lượt user→bot hoàn chỉnh; kết quả TTS độc lập nêu ở mục 4.

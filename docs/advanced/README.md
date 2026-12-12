# Bài nâng cao (chọn ít nhất 1)

Mỗi bài cần: code + test mới, cập nhật `ARCHITECTURE.md`, và số liệu trước/sau trong
`docs/EVALUATION.md`.

## A. Retrieval bằng embedding

Thay tìm kiếm từ khoá bằng embedding (ví dụ OpenAI `text-embedding-3-small`, cache vector ra
file). Giữ nguyên interface `KnowledgeBase.search(query, top_k, min_score) -> list[Hit]` để
`tools.py`, `evaluation.py` và test không phải đổi. So sánh `voice-agent eval` trước/sau, đặc
biệt với câu dùng từ đồng nghĩa (ví dụ "bot phản hồi chậm" ↔ "độ trễ").

## B. Thêm tool thứ hai

Thêm một tool có dữ liệu thay đổi, ví dụ `get_schedule(date)` đọc từ file JSON hoặc
`get_current_time()`. Viết logic thuần Python + test như `search_knowledge`, rồi đăng ký trong
`bot.py`. Cập nhật system prompt để LLM biết khi nào dùng tool nào. Chứng minh bằng transcript.

## C. Đo latency tự động

Viết một observer Pipecat (`pipecat.observers`) ghi thời điểm `UserStoppedSpeakingFrame` và
`BotStartedSpeakingFrame` cho mỗi lượt, tính latency và ghi vào transcript JSONL. Thêm lệnh
`voice-agent latency logs/transcript-*.jsonl` in trung bình và p90.

### Cách chạy trong repo này

Pipeline ghi từng lượt thành dòng JSON có `role: "latency"`, thời gian đơn điệu của hai frame,
và `latency_seconds`. Các dòng hội thoại vẫn được giữ nguyên. Đo một hay nhiều phiên bằng:

```bash
voice-agent latency logs/transcript-*.jsonl
```

Lệnh in số lượt, trung bình và p90 (nearest-rank). Để có số liệu so sánh trước/sau, chạy cùng
một bộ câu hỏi trên baseline và trên nhánh có observer, rồi ghi kết quả thực đo vào
`ARCHITECTURE.md` và `docs/EVALUATION.md`; không dùng số ví dụ hoặc số ước lượng.

## D. Xử lý im lặng và kết thúc hội thoại

Dùng sự kiện `on_user_turn_idle` của user aggregator: sau N giây im lặng thì hỏi
"Bạn còn câu hỏi nào không?", lần hai thì chào và kết thúc. Thêm biến `.env` cho N.

## E. Speech-to-speech

Thay pipeline cascade bằng một model realtime speech-to-speech (Pipecat có service cho OpenAI
Realtime, Gemini Live). Giữ tool `search_knowledge`. So sánh latency, chất lượng tiếng Việt,
khả năng grounding và chi phí với cascade.

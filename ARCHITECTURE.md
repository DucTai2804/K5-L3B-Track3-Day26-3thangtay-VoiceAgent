# VinCoffee — Architecture & Tuning Record

> Phạm vi Người 2: baseline, tuning, kiến trúc và video demo.
> Tài liệu mô tả source tại commit nền `be38cfc` và thay đổi trên nhánh Người 2.
> Đã tích hợp KB/eval VinCoffee và observer latency từ `main` tại `8a4968a`.
> Đã đo 4 cấu hình × 5 câu VinCoffee bằng WebRTC tổng hợp với key VieNeu mới.
> Chọn concise (VAD 0.2s / 150 token); video 111,49 giây đã upload Drive; link ở `report/README.md`.

## 1. System overview

VinCoffee là trợ lý hỏi đáp bằng tiếng Việt dành cho khách quán cà phê/trà sữa.
Agent tên Minh, tư vấn ngắn gọn, thân thiện. Phạm vi trả lời do `knowledge/faq.md`
quyết định; chỉ giới thiệu menu, giá, giờ mở cửa, dịch vụ khi KB thực sự có thông tin.
KB hiện có 16 mục VinCoffee của Người 1. Bộ eval có 20 câu (16 trong phạm vi, 4 ngoài
phạm vi); kiểm tra retrieval trên nhánh đã tích hợp đạt 100% (20/20).

```mermaid
flowchart LR
    Mic[Micro trình duyệt] --> RTC[SmallWebRTC input]
    RTC --> STT[STT]
    STT --> User[User context aggregator + Silero VAD / turn detection]
    User --> LLM[LLM]
    LLM <-->|search_knowledge| KB[knowledge/faq.md]
    LLM --> TTS[TTS streaming]
    TTS --> Out[WebRTC output]
    Out --> Speaker[Loa / tai nghe]
    Out --> Assistant[Assistant context aggregator]
    User -. on_user_turn_stopped .-> Log[logs/transcript-session.jsonl]
    Assistant -. on_assistant_turn_stopped .-> Log
    User -. VADUserStoppedSpeakingFrame .-> Latency[UserBotLatencyObserver]
    Out -. BotStartedSpeakingFrame .-> Latency
    Latency -. latency_seconds .-> Log
```

`src/voice_agent/bot.py` ghép transport, STT, user aggregator, LLM, TTS, output và
assistant aggregator theo thứ tự này. VAD được gắn vào user aggregator, không phải
processor độc lập đặt trước STT trong danh sách pipeline. `LLMContext` giữ lịch sử
và khai báo tool. Khi client sẵn sàng, bot đọc greeting; khi client ngắt kết nối,
runner hủy phiên. UI mặc định ở `http://localhost:7860/client`.

## 2. Thành phần và cấu hình chọn cho VinCoffee

Provider/model lấy từ `.env`; cần giữ cố định trong một vòng so sánh bốn profile.
Bảng dưới ghi bộ dịch vụ đã xác thực bằng API thật ngày 12/12/2026.
Baseline của đề dùng OpenAI; các thí nghiệm nhóm dùng bộ dịch vụ dưới đây cố định.

| Thành phần | Cấu hình dịch vụ hiện tại | Tham số chung | Cơ sở lựa chọn / trạng thái |
| --- | --- | --- | --- |
| STT | Deepgram / `nova-3` | `AGENT_LANGUAGE=vi` | Đã nhận dạng được tiếng Việt từ âm thanh tổng hợp |
| LLM | Gateway `1gw.gwai.cloud` / tên model `grok-4.7` do bên bán cung cấp | `LLM_API=responses`, temperature 0.3, max tokens 150 | Responses HTTP hoạt động; Chat Completions bị gateway trả 403. Chưa kiểm chứng được model phía sau gateway |
| TTS | VieNeu Cloud / `vieneu-v4` | voice `dang-quan`, speed 1.0, PCM mono 24 kHz | Adapter `vieneu.py` đã tạo âm thanh từ câu trả lời streaming |
| VAD / turn-taking | Silero + cơ chế user turn của Pipecat | stop 0.2s, confidence 0.7, interruptions true | Chọn `concise` sau so sánh bốn profile; chi tiết mục 4 |
| Knowledge | Markdown + retrieval từ khóa/IDF; 16 mục VinCoffee | top-k 3, min-score 0.2 | Đã tích hợp dữ liệu Người 1; retrieval 20/20 |
| Transport / logs | SmallWebRTC / JSONL | port 7860 | Transcript lưu văn bản, metrics service in terminal |

Persona chung: “Nhân viên tư vấn thân thiện, nói ngắn gọn, tự nhiên bằng tiếng Việt
của quán VinCoffee.” Greeting: “Xin chào, mình là Minh từ VinCoffee. Mình có thể giúp
gì cho bạn hôm nay?” Các profile ở `configs/tuning/profiles.json`.

`services.py` còn hỗ trợ OpenAI, Anthropic LLM và Cartesia TTS. `LLM_BASE_URL`
chỉ tác động LLM tương thích OpenAI; key đặt trong `OPENAI_API_KEY` khi dùng adapter này.
Không đưa key hoặc URL có thông tin xác thực vào báo cáo. Profile không chứa provider,
model hoặc key nên dùng được với bộ dịch vụ đã chọn trong `.env`.

`LLM_API=responses` chọn `OpenAIResponsesHttpLLMService`, không dùng WebSocket OpenAI.
`VIENEU_API_KEY` và `TTS_BASE_URL` độc lập với key/URL Grok. Người dùng đã cho phép gửi
đoạn KB truy xuất tới gateway Grok và câu trả lời tới VieNeu để kiểm tra.

Cấu hình chọn: `concise`, VAD 0.2s và max tokens 150, dựa trên vòng VinCoffee mới.
Các giá trị còn lại giữ như bảng; chưa thử tổ hợp VAD 0.6s + 150 token.

## 3. Grounding và an toàn

`prompts.py` yêu cầu gọi `search_knowledge` trước mọi câu hỏi kiến thức và chỉ dùng
thông tin tool trả về. Với `found=false`, bot xin lỗi vì chưa có thông tin trong tài liệu
rồi gợi ý chủ đề khác. Chào hỏi/cảm ơn/tạm biệt không bắt buộc gọi tool; câu mơ hồ cần hỏi lại.
Câu trả lời tối đa ba câu ngắn, tránh Markdown, emoji, bảng vì sẽ được đọc thành tiếng.

`knowledge.py` chuẩn hóa chữ thường và dấu tiếng Việt, tách unigram/bigram, dùng IDF;
khớp heading có trọng số 1.0, phần trả lời 0.6. Tool trả tối đa `KB_TOP_K` kết quả
vượt `KB_MIN_SCORE`. Truy vấn rỗng trả `found=false`. Ngưỡng 0.2 chỉ là baseline;
Người 1 cần kiểm tra với bộ eval mới, đặc biệt câu ngoài phạm vi.

Grounding hiện được yêu cầu bằng prompt, chưa có lớp cưỡng chế hay kiểm chứng tự động
đối với mọi phát biểu của LLM. Retrieval accuracy offline không chứng minh STT, TTS
và câu trả lời end-to-end đều đúng; cần đánh giá bằng giọng nói riêng.

`TranscriptLogger` ghi timestamp, session, role, text và cờ như `interrupted`/`greeting`;
observer Người 3 bổ sung dòng `role=latency` có `latency_seconds`. Lệnh
`voice-agent latency logs/transcript-*.jsonl` tổng hợp trung bình/p90 theo nearest-rank.
không ghi audio hoặc API key. Văn bản câu hỏi vẫn có thể chứa thông tin cá nhân, nên chỉ
trích đoạn đã làm sạch vào báo cáo. Giữ `.env`, log thô và video ngoài Git.

## 4. Thí nghiệm tuning VinCoffee

Đã đo bốn profile, năm câu mỗi profile, trên KB VinCoffee 16 mục bằng âm thanh tổng hợp
qua WebRTC và các API thật. Cùng bộ PCM, thứ tự câu, provider/model; mỗi profile chỉ
đổi một tham số so với baseline. Lời chào không tính vào bảng. Không dùng số đo KB mẫu cũ.

| Profile | Thay đổi so baseline | PCM client TB / p90 (s) | Observer TB / p90 (s) | Đúng / tổng | Câu bị tách lượt | Bot phát tiếng sớm |
| --- | --- | --- | --- | --- | --- | --- |
| baseline | VAD 0.2s, max tokens 300 | 6.286 / 7.122 | 5.992 / 6.814 | 5/5 | 5/5 | 0 |
| vad-balanced | Chỉ VAD 0.6s | 6.865 / 8.371 | 6.561 / 8.026 | 5/5 | 0/5 | 0 |
| vad-patient | Chỉ VAD 1.0s | 7.221 / 8.498 | 6.922 / 8.167 | 5/5 | 0/5 | 0 |
| concise | Chỉ max tokens 150 | 5.396 / 5.637 | 5.113 / 5.374 | 5/5 | 5/5 | 0 |

Mỗi hàng có năm mẫu hợp lệ cho mỗi loại metric. PCM client tính từ mẫu input cuối vượt
biên độ tuyệt đối 400 đến frame output đầu nhận tại aiortc vượt cùng ngưỡng; đồng hồ
monotonic, input 24 kHz, frame 20ms, có jitter buffer/giải mã, không gồm loa vật lý.
Observer là metric riêng do Pipecat tính và ghi qua observer Người 3. Không cộng TTFB
STT/LLM/TTS làm E2E, không gộp hai metric. P90 nearest-rank với n=5 bằng mẫu lớn nhất.

Chọn **concise: VAD 0.2s, max tokens 150** cho FAQ ngắn đã thử. Độ đúng giữ 5/5, không
thấy câu trả lời bị cắt cụt trong bản ghi đối chiếu; PCM client TB thấp hơn baseline
khoảng 14,2% trong lần chạy này. VAD 0.6s/1.0s tránh tách đôi câu nhưng chậm hơn, phù hợp
làm lựa chọn riêng khi ưu tiên chờ người nói ngập ngừng. Chưa đo tổ hợp 0.6s/150 token.

Giới hạn: một lượt mỗi câu, profile theo thứ tự cố định, cache/mạng/provider có thể ảnh
hưởng. Không khẳng định 150 token là nguyên nhân duy nhất hoặc cấu hình tối ưu chung.
Chưa đo micro/loa/tiếng vọng hoặc barge-in trực tiếp trong benchmark. Bảng 20 câu giọng
nói Người 1 được giữ với cấu hình cũ; năm câu tổng hợp không thay cho bộ đánh giá đó.

Chi tiết, câu hỏi, nhận xét và provenance: `docs/tuning/VINCOFFEE_RESULTS.md`;
số đo từng lượt: `docs/tuning/measurements-vincoffee.csv`. Số đo lịch sử trên KB mẫu giữ
riêng tại `docs/tuning/RESULTS.md`, không gán sang domain mới.

## 5. Failure policy

| Tình huống | Source hiện tại và cách xử lý khi đánh giá | Bằng chứng |
| --- | --- | --- |
| Ngoài tài liệu | Kiểm tra mới với phở/bún chả: tool không tìm thấy và model từ chối; Người 1 báo cáo 4/4 câu ngoài phạm vi | `docs/INTEGRATION_CHECK.md`, `docs/EVALUATION.md`; transcript micro cũ thuộc KB mẫu |
| STT sai / câu mơ hồ | Prompt yêu cầu hỏi lại; lỗi từ tiếng Anh trong benchmark vẫn được sửa theo ngữ cảnh | Đã thấy STT sai từ; chưa thử có hệ thống câu mơ hồ |
| Người dùng ngắt lời | `ALLOW_INTERRUPTIONS=true`; người dùng xác nhận thử xong sau hướng dẫn | Chưa có video hoặc bằng chứng thời gian dừng âm thanh để chấm barge-in |
| Không cho ngắt lời | `false` gắn `AlwaysUserMuteStrategy`; không dùng cho video có yêu cầu barge-in | Chưa thử trực tiếp; giữ true trong cả bốn profile |
| Thiếu key / sai cấu hình | `AgentConfig.validate()` báo lỗi trước khi chạy pipeline | Unit test pass; cấu hình thực tế và xác thực API đều pass |
| 401/429/timeout trong phiên | VieNeu 429 phát ErrorFrame, không có tiếng trả lời; không có fallback riêng. Khi quota ngày hết phải chờ reset hoặc dùng quyền API hợp lệ | Đã gặp quota trial 50 API/ngày lúc khoảng 18:12 ngày 12/12; reset 00:00 ngày 13/12/2026, giờ Việt Nam. 401/timeout chưa thử chủ động |
| Im lặng lâu | Chưa có xử lý idle riêng trong `bot.py`; bài D thuộc Người 3 nếu nhóm chọn | Chưa triển khai trong phạm vi Người 2 |
| Tiếng vọng / bot tự ngắt | Dùng tai nghe, kiểm tra micro; điều chỉnh confidence nếu cần và đo riêng | Chưa có phép đo tiếng vọng; benchmark không dùng micro/loa vật lý |

## 6. Reproducibility và bàn giao

- Nhánh Người 2: `feat/vincoffee-tuning-architecture`, nền `be38cfc`.
- Python thực tế 3.12.16, Pipecat 1.18.0 trên Windows; `.venv` đã được cài và kiểm tra.
  Dependency khai báo `pipecat-ai>=1.18,<2`; phải ghi lại phiên bản nếu đổi máy trước đo.
- Chạy `.\scripts\Start-Tuning.ps1 -Profile baseline` và lần lượt ba profile còn lại.
  Script giữ `.env`, áp dụng các tham số chung và một biến thể qua process environment;
  lưu manifest đã giới hạn trường ở `logs/tuning-*/manifest.json`.
- Benchmark VinCoffee chạy 22:35–22:43 ngày 12/12/2026 (GMT+7), Git `69d374d`,
  working tree sạch khi bắt đầu; Windows 11 build 26300, CPU Intel Family 6 Model 140,
  8 luồng; Python 3.12.16, Pipecat 1.18.0. Đầu vào tổng hợp, WebRTC local và API Internet.
- KB SHA256: `6f169ee8379a4cbe9a3a704a335d1e1c4cd26a010e76eff3d27d65f2b58a5043`.
  Raw cục bộ: `logs/benchmark-20261212-153540/`; CSV: `docs/tuning/measurements-vincoffee.csv`.
  Provenance và kết quả KB mẫu cũ giữ riêng tại `docs/tuning/RESULTS.md`.
- Lệnh kiểm tra: `ruff check .`, `pytest -q`, `voice-agent eval`, `voice-agent submission-check`.
- Người 2 điền phần video trong `report/README.md`; đã khai báo phần Codex hỗ trợ Người 2,
  Người 3 bổ sung khai báo công cụ của các thành viên khác nếu có.
  Video 111,49 giây đã upload; link trực tiếp và quyền xem công khai đã kiểm tra.

Kết quả kiểm tra kết nối và giới hạn bằng chứng: `docs/PROVIDER_CHECK.md`.
Trạng thái tích hợp mới: `docs/INTEGRATION_CHECK.md`. Đánh giá 20 câu giọng nói do
Người 1 báo cáo được giữ trong `docs/EVALUATION.md`; không thay bằng số đo benchmark cũ.

Code, tuning và hồ sơ đã có; GitHub Actions đã được bật cho repo fork, hỗ trợ chạy tay
workflow `quality`. Trước khi nộp kiểm tra CI xanh ở tab Actions và xem lại video đủ
ba tình huống, rõ hai nguồn tiếng. Đánh giá 20 câu
giọng nói của Người 1 dùng cấu hình 300 token; cấu hình 150 token chỉ có bộ tuning
5 câu/profile, chưa chạy lại đủ 20 câu bằng micro.

# VinCoffee — Architecture & Tuning Record

> Phạm vi Người 2: baseline, tuning, kiến trúc và video demo.
> Tài liệu mô tả source tại commit nền `be38cfc` và thay đổi trên nhánh Người 2.
> Đã tích hợp KB/eval VinCoffee và observer latency từ `main` tại `8a4968a`.
> Bảng tuning bên dưới là số đo cũ trên KB mẫu Voice Agent, chưa phải số đo VinCoffee.
> Đo lại trên domain mới và video đang chờ quyền TTS còn lượt API.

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

## 2. Thành phần và cấu hình đề xuất cho VinCoffee

Provider/model lấy từ `.env`; cần giữ cố định trong một vòng so sánh bốn profile.
Bảng dưới ghi bộ dịch vụ đã xác thực bằng API thật ngày 12/12/2026.
Baseline của đề dùng OpenAI; các thí nghiệm nhóm dùng bộ dịch vụ dưới đây cố định.

| Thành phần | Cấu hình dịch vụ hiện tại | Tham số chung | Cơ sở lựa chọn / trạng thái |
| --- | --- | --- | --- |
| STT | Deepgram / `nova-3` | `AGENT_LANGUAGE=vi` | Đã nhận dạng được tiếng Việt từ âm thanh tổng hợp |
| LLM | Gateway `1gw.gwai.cloud` / tên model `grok-4.7` do bên bán cung cấp | `LLM_API=responses`, temperature 0.3, max tokens 300 | Responses HTTP hoạt động; Chat Completions bị gateway trả 403. Chưa kiểm chứng được model phía sau gateway |
| TTS | VieNeu Cloud / `vieneu-v4` | voice `dang-quan`, speed 1.0, PCM mono 24 kHz | Adapter `vieneu.py` đã tạo âm thanh từ câu trả lời streaming |
| VAD / turn-taking | Silero + cơ chế user turn của Pipecat | stop 0.6s, confidence 0.7, interruptions true | Chọn `vad-balanced` sau so sánh với 0.2s và 1.0s; chi tiết mục 4 |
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

Cấu hình đề xuất: `vad-balanced`, VAD 0.6s và max tokens 300, dựa trên phép đo trước khi
đổi KB. Các giá trị còn lại giữ như bảng; chưa thử tổ hợp VAD 0.6s + 150 token.
Chưa kết luận cấu hình tối ưu cho VinCoffee khi chưa đo lại cùng bộ câu hỏi domain mới.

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

## 4. Thí nghiệm tuning

### Phương pháp

**Phạm vi bảng số đo: KB mẫu Voice Agent trước khi tích hợp VinCoffee.** Sau khi đổi
KB, không dùng lại bảng này để tuyên bố đã đo domain mới. Xem `docs/INTEGRATION_CHECK.md`
cho trạng thái kiểm chứng sau ghép nhánh.

Chạy baseline và ba biến thể, cùng năm câu, cùng thứ tự và cùng KB/provider/model.
Âm thanh câu hỏi tổng hợp một lần rồi dùng lại. Mỗi profile dùng một phiên mới;
lời chào không tính vào bảng. Ba profile hoàn tất đủ năm câu; profile concise bị quota
ở câu 2. Kết quả chi tiết và giới hạn phép đo: `docs/tuning/RESULTS.md`.

Định nghĩa mục tiêu E2E là từ lúc người dùng ngừng nói đến âm thanh đầu tiên nghe được.
Trong phép thử này, dùng đại diện đo được: mẫu PCM đầu vào cuối có biên độ tuyệt đối
>400 đến frame PCM đầu tiên nhận ở client aiortc vượt cùng ngưỡng, theo đồng hồ monotonic.
Frame input 20ms; có jitter buffer/giải mã, không đo loa vật lý. TTFB service không thay
thế số đo này và không được cộng máy móc. Micro thật cần đo riêng khi hoàn thiện demo.

| Profile | Thay đổi so với baseline | Latency TB (s) | Lượt đo hợp lệ | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | --- | --- | --- | --- | --- |
| baseline | VAD 0.2s, max tokens 300 | 7.081 | 5 | 0 | 5/5 | Cả 5 câu bị tách thành nhiều lượt |
| vad-balanced | Chỉ VAD 0.6s | 6.315 | 5 | 0 | 5/5 | Không tách đôi câu; cấu hình chọn |
| vad-patient | Chỉ VAD 1.0s | 6.197 | 5 | 0 | 5/5 | Không tách đôi câu; trung bình gần 0.6s |
| concise | Chỉ max tokens 150 | 7.730, chỉ 1 lượt | 1 | 0 ở lượt hoàn tất | 1/1; chưa đủ | Câu 2 TTS 429; câu 3–5 chưa chạy |

Trung bình = tổng latency của lượt hợp lệ / số lượt hợp lệ. Báo riêng lượt lỗi API,
không thay latency thiếu bằng 0 hoặc bỏ lượt chậm mà không giải thích.

Quan sát baseline: 4/4 câu trong phạm vi đúng và từ chối đúng 1/1 câu giá vàng;
không phát hiện bot lên tiếng trước cuối câu trong năm câu tổng hợp. STT có lỗi từ tiếng
Anh nhưng model vẫn lấy đúng mục; cả năm câu bị chia thành lượt câu hỏi và lượt yêu cầu
trả lời ngắn. Micro thật đã hoạt động theo xác nhận người dùng, nhưng chưa có số đo tiếng
vọng hoặc đủ bộ năm câu nói thật; không gộp bằng chứng này với benchmark tổng hợp.

Chọn VAD 0.6s, giữ 300 token: không tách đôi câu trong bộ thử và trung bình thấp hơn
baseline khoảng 10,8%. Trung vị lại tăng từ 5.921s lên 6.045s; không khẳng định mọi câu
đều nhanh hơn. VAD 1.0s chỉ thấp hơn 0.118s về trung bình, không thêm lợi ích phân đoạn
trong bộ thử này, nên chọn mức chờ vừa phải 0.6s. Một lần chạy mỗi câu, thứ tự cố định
và cache/mạng/provider biến động chưa đủ để chứng minh quan hệ nhân quả hoặc tối ưu chung.

KB VinCoffee và observer Người 3 đã được tích hợp. Script benchmark mặc định chọn năm
câu VinCoffee và lưu cả số đo PCM tại client lẫn các mẫu observer vào trường riêng;
không gộp hai loại metric. Chưa chạy được vòng domain mới với key TTS đã hết lượt ngày.
Ba cấu hình cũ đáp ứng số lượng cấu hình của đề, nhưng cần đo lại để báo cáo khớp domain
cuối cùng. Profile concise cũ cũng chưa hoàn tất vì quota trial.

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
- Benchmark bắt đầu 18:06 ngày 12/12/2026 (GMT+7), Windows 11 build 26300; CPU Intel64
  Family 6 Model 140 Stepping 1, 8 luồng; Python 3.12.16, Pipecat 1.18.0. Không đo RAM,
  băng thông/ISP hoặc micro/tai nghe; đầu vào tổng hợp, WebRTC local và API Internet.
- KB SHA256: `86483ea3ff0dfef2559960d96c37bda50c3f9090a4bdeea65ad2afac27901141`.
  Git nền đầy đủ: `be38cfc4901bca15b9bd3ad9a0d1d16305b1f93d`, working tree dirty của
  nhánh Người 2. Số đo và manifest cục bộ: `logs/benchmark-20261212-110605/`;
  CSV tổng hợp được lưu tại `docs/tuning/measurements.csv`.
- Hash trên thuộc KB mẫu của vòng đo cũ. KB VinCoffee mới có SHA256
  `6f169ee8379a4cbe9a3a704a335d1e1c4cd26a010e76eff3d27d65f2b58a5043`, nhận từ
  `origin/main` tại `8a4968a`; chưa có bảng latency theo các profile trên hash mới.
- Lệnh kiểm tra: `ruff check .`, `pytest -q`, `voice-agent eval`, `voice-agent submission-check`.
- Người 2 điền phần video trong `report/README.md`; đã khai báo phần Codex hỗ trợ Người 2,
  Người 3 bổ sung khai báo công cụ của các thành viên khác nếu có.
  Kịch bản demo có sẵn trong báo cáo; video và link xem công khai chưa thực hiện.

Kết quả kiểm tra kết nối và giới hạn bằng chứng: `docs/PROVIDER_CHECK.md`.
Trạng thái tích hợp mới: `docs/INTEGRATION_CHECK.md`. Đánh giá 20 câu giọng nói do
Người 1 báo cáo được giữ trong `docs/EVALUATION.md`; không thay bằng số đo benchmark cũ.

Tài liệu kiến trúc đã ghi số đo và giới hạn bằng chứng; toàn bộ bài chưa sẵn sàng nộp
khi thiếu KB/eval domain, đánh giá bằng giọng nói đủ bộ, hồ sơ nhóm và video.

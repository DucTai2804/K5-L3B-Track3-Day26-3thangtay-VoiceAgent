# Kiểm tra kết nối dịch vụ — 12/12/2026

> Kết quả lịch sử phần dưới được thu trên KB mẫu trước khi ghép nhóm.
> VinCoffee 16 mục/20 câu và observer latency đã được tích hợp sau đó; trạng thái mới,
> kiểm tra 78 test và 3 lượt Grok/tool nằm tại `INTEGRATION_CHECK.md`.

Đây là kiểm tra kỹ thuật, chưa thay thế đánh giá CP1/CP4/CP5 bằng micro.
Không có API key trong tài liệu hoặc log kết quả được đưa vào Git.

## Cấu hình được kiểm tra

| Thành phần | Cấu hình | Kết quả |
| --- | --- | --- |
| LLM | Gateway Grok, `grok-4.7`, `LLM_API=responses` | Responses HTTP 200, streaming trả văn bản; tên model là nhãn do bên bán cấp |
| Chat Completions trên cùng gateway | `/v1/chat/completions` | HTTP 403; không dùng cho cấu hình này |
| TTS | VieNeu V4, `dang-quan` | HTTP 200; tạo được WAV và PCM streaming mono 24 kHz |
| STT | Deepgram Nova-3, tiếng Việt | HTTP 200; chép lại được âm thanh VieNeu |
| Môi trường | Python 3.12.16, Pipecat 1.18.0 | Đã cài trong `.venv` |

## Bằng chứng kiểm tra mẫu

Đã chạy câu hỏi mẫu “STT là gì?” qua Responses, yêu cầu tool `search_knowledge`, trả
kết quả mẫu “STT chuyển giọng nói thành văn bản.” cho model rồi đọc câu trả lời bằng
adapter VieNeu. Deepgram chép lại: “stt chuyển giọng nói thành văn bản”.

Các mốc đã xác minh: model trả function call đúng tên, nhận tool output, stream hoàn tất,
adapter tạo 132.000 byte PCM, không có lỗi TTS, Deepgram trả transcript không rỗng.
Đây là dữ liệu mẫu tự tạo, không phải lượt nói của thành viên nhóm.

Đã kiểm tra thêm KB thật sau khi người dùng cho phép: Grok gọi tool lấy mục STT,
trả lời đúng nội dung truy xuất; VieNeu đọc thành PCM; Deepgram chép lại được văn bản.

Kiểm tra offline sau khi thêm benchmark: 67 test pass, Ruff pass, retrieval KB mẫu
đạt 100% (10/10). Kiến trúc đã có số đo tuning thật; đánh giá giọng nói chưa điền,
chưa có video, KB chỉ 10 mục và eval chỉ 10 câu/2 câu ngoài phạm vi.

## Phần còn phải thử

### Phiên thử micro của người dùng

Đã có transcript thật `transcript-7c79934c.jsonl` và `transcript-f0934015.jsonl`.
Người dùng xác nhận đã hỏi và nghe bot trả lời trên trình duyệt.

| Câu STT ghi nhận | Hành vi bot trong transcript | Nhận xét |
| --- | --- | --- |
| “Cho tôi một ly Coffee đi.” | Từ chối vì tài liệu chưa có thông tin | Đúng với KB hiện tại còn là mẫu Voice Agent |
| “Quán có những cái gì vậy?” | Từ chối và gợi ý chủ đề khác | Cần KB VinCoffee của Người 1 để tư vấn quán |
| “Quán của bạn là cái gì?” | Từ chối vì chưa có thông tin | Chưa có nội dung quán trong KB |
| “Giá vàng hôm nay bao nhiêu?” và các lượt nói tiếp về giá vàng/cổ phiếu | Câu trả lời hoàn tất xin lỗi vì không có thông tin trong tài liệu | Có bằng chứng từ chối ngoài phạm vi; nhiều lượt chen giữa nên không gán một latency cho câu đầu |

Trong phiên thứ hai, STT tách lời ngập ngừng thành các đoạn như “À thôi nhầm,”,
“giá”, “cổ phiếu.”. Đây là quan sát cần thử lại ở profile VAD 0.6s và 1.0s,
chưa đủ bằng chứng để kết luận nguyên nhân hoặc chốt cấu hình.

Người dùng xác nhận thử xong sau hướng dẫn kiểm tra ngắt lời. Các câu assistant hoàn tất
trong hai transcript hiện đều có `interrupted=false`, nên chỉ ghi nhận xác nhận của người dùng,
chưa coi đó là bằng chứng tự động hay video cho barge-in. Không suy ra latency từ chênh lệch
timestamp transcript vì đây là mốc lưu lượt, không phải lúc phát tiếng đầu.

WebRTC đã được kiểm tra qua `/api/offer` bằng client aiortc gửi âm thanh tổng hợp
“STT là gì?”, không dùng micro cá nhân. Kết nối đạt `connected`, nhận 1.728 audio frame,
transcript người dùng đúng câu hỏi và assistant trả lời theo KB. RTVI phát đủ sự kiện
tool calling, STT, TTS và bot speaking. Đã sửa lỗi mã hóa cp1252 của process Pipecat con
trên Windows bằng cách truyền `PYTHONIOENCODING=utf-8`.

Phần còn phải thử trực tiếp:

- Ghi video barge-in và đánh giá chất lượng nghe; micro/loa đã được người dùng xác nhận hoạt động.
- Đã đo ba cấu hình đủ năm câu qua WebRTC, cấu hình thứ tư dừng do VieNeu quota 429;
  xem `docs/tuning/RESULTS.md`. Cần thử đủ concise khi quota reset và đo lại trên KB VinCoffee.
- KB VinCoffee cuối cùng, bộ eval mới, đánh giá toàn bộ câu hỏi và video.

Không dùng thời gian một HTTP request hay số đo kiểm tra mẫu làm latency hội thoại.
Log kỹ thuật và file audio kiểm tra giữ ở `logs/`, đã được Git bỏ qua.

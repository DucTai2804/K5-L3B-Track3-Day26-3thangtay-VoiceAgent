# Kết quả tuning Người 2 — 12/12/2026

> Đây là số đo lịch sử trên KB mẫu Voice Agent, SHA ghi ở cuối tài liệu. KB hiện tại đã
> đổi sang VinCoffee sau khi ghép `origin/main` tại `8a4968a`; không gán các số dưới đây
> cho domain mới. Trạng thái đo lại: `../INTEGRATION_CHECK.md`.

## Phạm vi và kết quả

Đã chạy đủ **ba cấu hình, năm câu mỗi cấu hình**, trên KB mẫu Voice Agent.
Cấu hình thứ tư (150 token) hoàn tất một câu rồi dừng do VieNeu HTTP 429.
Đây là **phép đo âm thanh tổng hợp qua WebRTC local và các API thật**, không phải
đo micro/loa của người dùng hoặc hoàn tất đánh giá giọng nói CP5.

| Profile | VAD (s) | Max tokens | Hoàn tất | Latency TB (s) | Trung vị (s) | Min–max (s) | Bot lên tiếng sớm | Câu bị tách thành nhiều lượt | Đúng KB / từ chối đúng |
| --- | ---: | ---: | --- | ---: | ---: | --- | ---: | --- | --- |
| baseline | 0.2 | 300 | 5/5 | 7.081 | 5.921 | 5.499–9.635 | 0 | 5/5 | 5/5 |
| vad-balanced | 0.6 | 300 | 5/5 | 6.315 | 6.045 | 4.982–7.948 | 0 | 0/5 | 5/5 |
| vad-patient | 1.0 | 300 | 5/5 | 6.197 | 6.087 | 5.656–6.745 | 0 | 0/5 | 5/5 |
| concise | 0.2 | 150 | 1/5; câu 2 lỗi 429; câu 3–5 chưa chạy | 7.730, chỉ một lượt | — | — | 0 ở lượt hoàn tất | 1/1 | 1/1; chưa đánh giá đủ |

Độ đúng được đối chiếu nội dung câu trả lời với FAQ: bốn câu trong phạm vi và một câu
giá vàng ngoài phạm vi. Ba profile hoàn chỉnh đều đúng 4/4 câu trong phạm vi và từ chối
đúng 1/1 câu ngoài phạm vi. Không chấm câu TTS lỗi là câu trả lời thành công.

## Chọn cấu hình

Chọn **`vad-balanced`: VAD_STOP_SECS=0.6, LLM_MAX_TOKENS=300** cho KB hiện tại.
So với baseline, số câu bị tách thành nhiều lượt giảm từ 5/5 xuống 0/5, độ đúng giữ nguyên.
Latency trung bình giảm khoảng 10,8% trong lần chạy này, nhưng trung vị tăng từ 5.921s
lên 6.045s; không khẳng định mọi câu đều nhanh hơn. VAD 1.0s có trung bình thấp hơn 0.118s,
nhưng không giảm thêm hiện tượng tách lượt. Chọn 0.6s làm mức chờ vừa phải cho hội thoại.

Đây là quyết định thực dụng cho bộ thử nhỏ, **không chứng minh VAD 0.6s là tối ưu chung**.
Thứ tự profile cố định, chỉ một lần chạy mỗi câu, provider/cache/mạng có thể ảnh hưởng
độ trễ. Cần đo lại sau khi merge KB VinCoffee và thử cách nói ngập ngừng của người dùng.
Không gộp VAD 0.6s với 150 token rồi tuyên bố đã đo cấu hình kết hợp: cấu hình đó chưa thử.

## Phương pháp đo

- Bộ âm thanh cố định: năm câu bên dưới, tổng hợp một lần bằng VieNeu rồi cache PCM.
- Mỗi profile dùng một phiên hội thoại mới, cùng thứ tự câu. Lời chào dùng để ổn định
  kết nối và không tính vào bảng; không có một câu hỏi warm-up riêng.
- Một đồng hồ monotonic trên máy client: mốc đầu là mẫu PCM đầu vào cuối vượt biên độ
  tuyệt đối 400; mốc cuối là frame PCM đầu tiên nhận từ WebRTC vượt cùng ngưỡng.
- Input mono 24 kHz, frame 20ms. Jitter buffer và giải mã phía nhận được tính vào số đo;
  chưa tính loa vật lý. Không khẳng định tổng sai số chỉ bằng 20ms.
- Latency thiếu hoặc bot phát tiếng trước cuối câu không đổi thành 0. Bảng chỉ tính
  trung bình các lượt hoàn tất có mốc âm thanh hợp lệ và báo riêng các lỗi.
- TTFB của service được ghi ở log để chẩn đoán; không cộng TTFB làm latency E2E.

| # | Câu hỏi được tổng hợp và gửi vào WebRTC |
| --- | --- |
| 1 | Voice agent là cái gì vậy? Trả lời một câu thôi. |
| 2 | STT dùng để làm gì? Trả lời một câu thôi. |
| 3 | Làm sao giảm độ trễ của bot? Trả lời một câu thôi. |
| 4 | Ngắt lời bot nghĩa là gì? Trả lời một câu thôi. |
| 5 | Giá vàng hôm nay bao nhiêu? Trả lời một câu thôi. |

## Quan sát và lỗi

1. **STT sai từ tiếng Anh:** có nhận dạng lệch từ “agent” và “bot”. Model vẫn lấy đúng
   mục kiến thức, nên các lỗi này chưa làm sai câu trả lời trong bộ thử. Cần kiểm tra
   tên đồ uống/từ riêng sau khi đổi domain, không coi kết quả này là STT không lỗi.
2. **Một câu tổng hợp bị chia thành hai lượt:** ở VAD 0.2s, câu hỏi và phần yêu cầu
   trả lời ngắn bị tách. VAD 0.6s và 1.0s không gặp trong năm câu tương ứng. Đây là
   hiện tượng phân đoạn lượt nói, khác với việc bot phát âm thanh chen khi người dùng nói.
3. **Quota TTS:** ngày 12/12 lúc khoảng 18:12, VieNeu trả HTTP 429 cho câu 2 của profile
   concise. Kiểm tra riêng xác nhận trial giới hạn 50 API call/ngày, reset 00:00 giờ
   Việt Nam. Không tiếp tục câu 3–5 hoặc điền số liệu thay thế. Grok đã tạo văn bản cho
   câu 2 nhưng không có âm thanh; profile này chưa đủ năm câu để so sánh chất lượng.

Do đó, bot có thể còn nghe và xử lý văn bản nhưng không phát tiếng khi quota VieNeu hết.
Ghi nhận lỗi này để demo tránh nhầm thành lỗi micro/loa; chờ reset hoặc dùng gói/key
được nhà cung cấp cấp hợp lệ trước khi chạy thêm.

## Môi trường và bằng chứng

- Bắt đầu: **18:06 ngày 12/12/2026, GMT+7**. Python 3.12.16, Pipecat 1.18.0.
- OS: Windows 11 build 26300; CPU báo Intel64 Family 6 Model 140 Stepping 1, 8 luồng.
- WebRTC: client aiortc và server cùng máy, cổng 7870–7873; các API đi qua mạng Internet.
  Không đo tốc độ/ISP và không dùng micro/loa vật lý trong benchmark.
- LLM: nhãn `grok-4.7` tại gateway đã cấu hình, Responses HTTP; STT Deepgram Nova-3,
  `vi`; TTS VieNeu `vieneu-v4`, `dang-quan`, speed 1.0; temperature 0.3, top-k 3,
  min-score 0.2, VAD confidence 0.7, interruptions true.
- Git nền: `be38cfc4901bca15b9bd3ad9a0d1d16305b1f93d`, working tree có thay đổi nhánh Người 2.
- KB SHA256: `86483ea3ff0dfef2559960d96c37bda50c3f9090a4bdeea65ad2afac27901141`.
- Số đo từng lượt, không chứa key hoặc transcript thô: [measurements.csv](measurements.csv).
- Bằng chứng thô tại máy: `logs/benchmark-20261212-110605/` gồm manifest, JSON từng
  profile, log server, summary; transcript: `d6ba495d`, `6f901628`, `3985cb46`, `5f1f42a5`.
  Không commit log đầy đủ hoặc file âm thanh.
- Script tái lập: `scripts/benchmark_voice.py`; hướng dẫn `docs/TUNING_RUNBOOK.md`.

## Bàn giao cho nhóm

Người 1 cần thay KB/eval sang VinCoffee, đánh giá toàn bộ bộ câu hỏi bằng giọng nói và
hoàn thiện `docs/EVALUATION.md`. Người 2 đo lại trên KB mới và quay video 1–2 phút có
trả lời đúng, từ chối và ngắt lời. Người 3 tích hợp nhánh, cập nhật hồ sơ nhóm và CI.
Ba profile đầy đủ đáp ứng số lượng ≥3 cấu hình trong đề; kế hoạch nội bộ bốn profile
còn phần concise bị chặn quota. Chưa hoàn tất bài nộp hoặc video chỉ từ benchmark này.

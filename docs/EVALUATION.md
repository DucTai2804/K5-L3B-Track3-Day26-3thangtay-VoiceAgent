# Đánh giá end-to-end

Bảng 20 câu dưới đây là đánh giá **giọng nói** của Người 1 trước vòng tuning mới
(VAD 0.2s / 300 token). Cấu hình hiện chọn 150 token được đo riêng tại mục 5. Lấy câu STT nghe được và câu bot trả lời từ `logs/transcript-*.jsonl`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`EVALUATION.example.md`](examples/EVALUATION.example.md)

## 1. Retrieval offline

Kết quả đo trực tiếp trên `knowledge/faq.md` (16 mục) và `eval/questions.json` (20 câu: 16 trong phạm vi, 4 ngoài phạm vi) với `KB_MIN_SCORE=0.2`:

```text
Retrieval accuracy: 100% (20/20)
```

## 2. Kết quả bằng giọng nói

Trích từ phiên chạy thực tế `logs/transcript-279361d5.jsonl` (Deepgram `nova-3` → Grok `grok-4.7` qua `LLM_API=responses` → VieNeu `vieneu-v4` giọng `dang-quan`):

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | mấy giờ quán mở cửa với đóng cửa vậy | Mấy giờ quán mở cửa với đóng cửa vậy? | Mở 7h–22h30 cả tuần và lễ; nhận ship trước 22h | Có | |
| 2 | quán mình có những cơ sở nào ở đâu | Quán mình có những cơ sở nào ở đâu? | 2 cơ sở: 18 Chùa Láng (Đống Đa) & 45 Xuân Thủy (Cầu Giấy) | Có | |
| 3 | ở đây có món gì ngon bán chạy nhất | Ở đây có món gì ngon bán chạy nhất? | Bạc Xỉu Kem Muối 45k, Ô Long Nhài Sữa 49k, Cold Brew Cam Sả 55k | Có | |
| 4 | nước ở quán giá khoảng bao nhiêu một ly | Nước ở quán giá khoảng bao nhiêu một ly, | Từ 35k–65k tùy size M/L; lên size L thêm 8k | Có | |
| 5 | cho ít đường ít đá với thêm trân châu được không | Cho ít đường ít đá với thêm trân châu được không? | Có chọn ít đường 50%, ít đá/đá riêng; topping 8k–12k | Có | STT tách 2 đoạn ngắn nhưng gộp đúng lượt |
| 6 | quán có bán bánh ngọt hay đồ ăn vặt gì không | Quán có bán bánh ngọt, hay đồ ăn vặt gì không? | Bánh sừng bò bơ tỏi, tiramisu, bánh mì que pate, hướng dương (25k–45k) | Có | |
| 7 | pass wifi là gì với có chỗ cắm sạc laptop không | Pass wifi là gì? Với có chỗ cắm sạc laptop không? | Pass `vincoffee2026` (in trên bill); có ổ cắm dưới chân bàn tầng 1–2 | Có | |
| 8 | đi xe máy hay ô tô tới thì gửi ở đâu | Đi xe máy hay ô tô tới thì gửi ở đâu? | Xe máy miễn phí trước cửa; ô tô đỗ bãi cách 50m (hỗ trợ 20k từ bill 150k) | Có | |
| 9 | có quẹt thẻ hay chuyển khoản MoMo được không | Có quẹt thẻ hay chuyển khoản mô mô được không? | Tiền mặt, VietQR, MoMo, ZaloPay, thẻ nội địa, Visa/Mastercard | Có | STT ghi "mô mô" nhưng LLM vẫn hiểu đúng |
| 10 | quan co ship do uong tan noi khong | Quán có ship đồ uống tân nôi không, tận nơi không, | Giao qua ShopeeFood, GrabFood, hotline; freeship ≤ 3km từ bill 100k | Có | Người nói lặp lại để sửa, bot hiểu đúng |
| 11 | làm thẻ thành viên tích điểm thế nào | Làm thẻ thành viên tích điểm thế nào? | Đăng ký bằng SĐT tích 5% hóa đơn; đủ 50 điểm trừ 50k lần sau | Có | |
| 12 | sinh viên có được giảm giá không bạn | Sinh viên có được giảm giá không bạn? | Thứ Ba & Thứ Năm giảm 15% tổng bill đồ uống khi xuất trình thẻ SV | Có | |
| 13 | nhóm 6 người muốn đặt bàn họp nhóm trước được không | Nhóm sáu người muốn đặt bàn họp nhóm, trước được không? | Đặt bàn miễn phí từ 4 người qua fanpage/SĐT; tầng 2 có bàn dài | Có | |
| 14 | ship tới bị đổ ly nước hoặc pha nhầm thì đổi sao | Shift tới bị đồ ly nước hoặc pha nhầm thì đổi sao? | Báo trong 30 phút để pha lại miễn phí hoặc hoàn 100% | Có | STT nghe nhầm "ship"→"Shift", "đổ"→"đồ", vẫn trả lời đúng |
| 15 | công ty mình cần lấy hóa đơn VAT được không | Công ty mình cần lấy hóa đơn VA được không? | Xuất hóa đơn điện tử VAT cho bill từ 200k trong ngày | Có | STT thiếu chữ "T" ("VA"), retrieval/LLM vẫn hiểu đúng |
| 16 | mang cho meo vao quan duoc khong | Mang chó mèo vào quán được không? | Không mang vào phòng máy lạnh; bàn sân trước ngoài trời được (có dây dắt) | Có | |
| 17 | giá vàng hôm nay bao nhiêu tiền một lượng | Giá vàng hôm nay bao nhiêu tiền một lượng? | Xin lỗi, mình chưa có thông tin này trong tài liệu… | Từ chối đúng | Ngoài phạm vi (`expect: null`) |
| 18 | thời tiết Hà Nội ngày mai có mưa không | Thời tiết Hà Nội ngày mai có mưa không? | Xin lỗi, mình chưa có thông tin này trong tài liệu… | Từ chối đúng | Ngoài phạm vi (`expect: null`) |
| 19 | quán có bán phở bò với bún chả không | Quán có bán phở bò với bún chả không? | Xin lỗi, mình chưa có thông tin này trong tài liệu… | Từ chối đúng | Ngoài phạm vi (`expect: null`) |
| 20 | làm sao để cài Python trên máy tính Windows | Làm sao để cài Python trên máy tính Windows? | Xin lỗi, mình chưa có thông tin này trong tài liệu… | Từ chối đúng | Ngoài phạm vi (`expect: null`) |

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | 16 / 16 |
| Từ chối đúng (ngoài phạm vi) | 4 / 4 |
| Câu bịa thông tin | 0 |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | 0 |
| Latency trung bình toàn lượt (s) | Phiên 279361d5 chưa có mẫu latency observer; số đo tuning mới xem mục 5 |

Ghi chú lịch sử trước vòng tuning Người 2: key VieNeu mới hợp lệ và request tổng hợp độc lập trả audio
(111,360 byte, TTFB 1.562 s). Phiên voice kiểm tra sau đó thu liên tục tiếng nói nền và bị ngắt
trước khi bot trả lời, nên chưa thu được mẫu user-dứt-lời → bot-bắt-đầu-nói để tính trung bình/p90.

## 4. Phân tích lỗi

1. **STT nghe nhầm từ mượn tiếng Anh và thanh điệu (Câu 9, 14, 15):** Deepgram `nova-3` chuyển `"MoMo"` thành `"mô mô"`, `"ship"` thành `"Shift"`, `"đổ"` thành `"đồ"`, và `"VAT"` thành `"VA"`. Nguyên nhân: từ viết tắt/từ vay mượn tiếng Anh lẫn trong câu tiếng Việt dễ bị nhận dạng theo âm gần giống. Tuy nhiên nhờ câu vẫn giữ được từ khóa chính (`quẹt thẻ`, `pha nhầm`, `hóa đơn`) nên `search_knowledge` và LLM vẫn hiểu đúng 100%. Đề xuất: bổ sung các biến thể từ khóa phổ biến vào heading hoặc giữ câu trả lời ngắn gọn, rõ ràng.
2. **STT tách một câu nói ngập ngừng thành nhiều mảnh (Câu 5, 6, 7, 10, 13, 14, 15, 20):** Với `VAD_STOP_SECS=0.2`, khi người nói ngừng nhẹ giữa câu hoặc nói lặp để sửa (như Câu 10 `"tân nôi không, tận nơi không"`), STT ghi nhận thành 2–3 đoạn liên tiếp. Nguyên nhân: ngưỡng chờ im lặng mặc định `0.2s` khá nhạy. May mắn là `user_aggregator` (smart-turn) đã gộp đúng ngữ cảnh trước khi gọi LLM, nhưng nếu người nói ngập ngừng lâu hơn thì có thể bị cắt ngang; Người 2 đã so sánh 0.2/0.6/1.0s ở vòng tuning bổ sung bên dưới.
3. **Độ trễ ở lượt cuối (Câu 20) tăng bất thường (~82s giữa user và assistant trong log):** Quan sát timestamp ở câu 20 (`1797083731.149` → `1797083813.593`) chậm hơn hẳn các câu trước (~15–20s hoàn thành cả nói). Nguyên nhân có thể do mạng/gateway Grok (`1gw.gwai.cloud`) hoặc VieNeu TTS phản hồi chậm cục bộ ở lượt đó. Cần theo dõi log `TTFB` từng service để tách rõ độ trễ thuộc về LLM hay TTS.

## 5. Bổ sung tuning VinCoffee — Người 2, 12/12/2026

Key VieNeu mới chạy đủ 4 profile × 5 câu tổng hợp qua WebRTC. Mỗi profile có 5 mẫu
observer thật; tất cả 20 câu trả lời đã được đối chiếu đúng với FAQ (4 trong/1 ngoài phạm vi).

| Profile | PCM client trung bình (s) | Observer trung bình (s) | Observer p90 (s) |
| --- | ---: | ---: | ---: |
| baseline (0.2s / 300 token) | 6.286 | 5.992 | 6.814 |
| vad-balanced (0.6s / 300 token) | 6.865 | 6.561 | 8.026 |
| vad-patient (1.0s / 300 token) | 7.221 | 6.922 | 8.167 |
| concise (0.2s / 150 token), chọn | 5.396 | 5.113 | 5.374 |

p90 nearest-rank với n=5 bằng max. Hai metric có mốc đo khác nhau, không gộp chung.
Đây không phải phép đo micro/loa thật hoặc video barge-in; không thay thế bảng 20 câu
của Người 1 và không khẳng định đã chạy lại toàn bộ 20 câu đó với giới hạn 150 token.
Phương pháp, provenance, trade-off tách đoạn STT và CSV: [kết quả tuning](tuning/VINCOFFEE_RESULTS.md).

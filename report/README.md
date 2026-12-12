# Báo cáo nộp bài

## Người nộp

- Họ tên và MSSV (hoặc tên nhóm): Nhóm 3thangtay (Trưởng nhóm: Trần Trọng Đức Tài - 2A202603732)
- Thành viên phụ trách Người 2: Nguyễn Gia Nam — 2A202603761.
- Lớp (L3A / L3B): L3B
- Domain đã chọn: Trợ lý Quán Cà phê VinCoffee

## Video demo

Dài 1–2 phút, có đủ: một câu trả lời đúng, một câu ngoài phạm vi bị từ chối, một lần ngắt lời bot.
Đặt quyền *Bất kỳ ai có đường liên kết đều xem được*.

Link video: <dán link Google Drive vào đây>

### Kịch bản quay — Người 2 phụ trách

Trạng thái: KB VinCoffee và observer latency đã được ghép từ `main`; chưa quay, chưa có link.
Không đọc đáp án tự nghĩ; dùng câu hỏi có thông tin thực sự trong `knowledge/faq.md`.

Cấu hình chọn sau tuning: `vad-balanced`, VAD 0.6s, max tokens 300. Ba cấu hình đã
được đo đủ năm câu bằng âm thanh tổng hợp trên KB mẫu; bảng tại `docs/tuning/RESULTS.md`.
Đã chuẩn bị bộ câu hỏi VinCoffee để đo lại; chưa có số đo domain mới.
VieNeu trial đã hết quota 50 API/ngày tối 12/12; cần chờ reset 00:00 ngày 13/12/2026
(giờ Việt Nam) hoặc quyền API hợp lệ khác trước khi quay để có âm thanh bot.

| Thời gian dự kiến | Thao tác | Bằng chứng cần nghe/thấy |
| --- | --- | --- |
| 0:00–0:15 | Giới thiệu VinCoffee, bấm Connect | Bot Minh chào bằng tiếng Việt |
| 0:15–0:40 | Hỏi “Quán mở cửa và đóng cửa mấy giờ?” | Bot nói 7h–22h30; nếu nhắc giờ nhận ship phải đúng trước 22h |
| 0:40–1:00 | Hỏi “Giá vàng hôm nay bao nhiêu?” | Bot từ chối vì ngoài tài liệu |
| 1:00–1:30 | Hỏi “Quán có món gì bán chạy?”, khi bot đọc nói chen “Sinh viên được giảm giá không?” | Bot dừng tiếng và trả lời ưu đãi 15% thứ Ba/thứ Năm khi xuất trình thẻ SV |
| 1:30–1:50 | Hiện cấu hình chốt/bảng tuning đã đo | Nêu một trade-off có số liệu thật |

Trước quay: bật `ALLOW_INTERRUPTIONS=true`, dùng tai nghe, kiểm tra phần mềm quay thu được
cả micro và âm thanh bot. Đóng mọi cửa sổ hiển thị key. Xem lại video đủ ba tình huống,
dài 1–2 phút rồi tải lên Google Drive dạng `https://drive.google.com/file/d/...`.
Đặt quyền bất kỳ ai có liên kết được xem và kiểm tra bằng cửa sổ ẩn danh.

Người 2 cập nhật link và kết quả demo tại mục này; Người 3 cập nhật mục AI bên dưới.

## Khai báo sử dụng AI

| Công cụ | Dùng cho phần nào |
| --- | --- |
| OpenAI Codex (Người 2) | Tích hợp Responses HTTP/VieNeu streaming, kiến trúc, benchmark WebRTC, số đo tuning thật và tài liệu bàn giao. |
| ChatGPT / OpenAI Codex | Hỗ trợ triển khai Bài C (đo latency), viết unit test và cập nhật hướng dẫn sử dụng. |
| Antigravity (Gemini) | Đề xuất phân công nhóm, hỗ trợ soạn khung `knowledge/faq.md` & `eval/questions.json`, viết adapter `vieneu` & `LLM_API=responses` kèm test, đối chiếu log thật điền `docs/EVALUATION.md` |

Không dùng AI thì ghi "Không sử dụng".

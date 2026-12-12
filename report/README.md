# Báo cáo nộp bài

## Người nộp

- Họ tên và MSSV (hoặc tên nhóm): Nhóm 3thangtay (Trưởng nhóm: Trần Trọng Đức Tài - 2A202603732)
- Thành viên phụ trách Người 2: Nguyễn Gia Nam — 2A202603761.
- Lớp (L3A / L3B): L3B
- Domain đã chọn: Trợ lý Quán Cà phê VinCoffee

## Video demo

Dài 1–2 phút, có đủ: một câu trả lời đúng, một câu ngoài phạm vi bị từ chối, một lần ngắt lời bot.
Đặt quyền *Bất kỳ ai có đường liên kết đều xem được*.

Link video: https://drive.google.com/file/d/1RWT3x5NKGXZgGTcGipVIE4GN9utqguie/view

Thư mục: https://drive.google.com/drive/folders/1oWUsEYbFr03ovvQHvA6v7IOeQF4Erw3G

### Kịch bản quay — Người 2 phụ trách

Trạng thái: Gia Nam đã quay video ngày 12/12/2026, file `Video demo.mp4`.
Kiểm tra metadata: dài 111,49 giây (1 phút 51 giây), hình 1920×1008, có track âm thanh AAC stereo.
Đã kiểm tra file trên Drive và quyền bất kỳ ai có liên kết đều xem được. Tại thời điểm
kiểm tra, Drive còn xử lý video nên chưa phát trực tiếp; chưa rà soát nội dung/độ rõ
hai nguồn tiếng. Cần kiểm tra phát lại sau khi xử lý xong.
Không đọc đáp án tự nghĩ; dùng câu hỏi có thông tin thực sự trong `knowledge/faq.md`.

Cấu hình chọn sau tuning: `concise`, VAD 0.2s, max tokens 150. Đã đo đủ bốn
cấu hình × năm câu VinCoffee bằng âm thanh tổng hợp qua WebRTC, mỗi cấu hình đúng 5/5.
PCM client trung bình concise 5.396s; observer 5.113s. Chi tiết:
`docs/tuning/VINCOFFEE_RESULTS.md`. Key VieNeu mới hoạt động trong cả vòng đo.
Đã quay video; chưa xác nhận kiểm tra micro đủ bộ 20 câu ở cấu hình mới.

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

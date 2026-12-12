# Báo cáo nộp bài

## Người nộp

- Họ tên và MSSV (hoặc tên nhóm): 3thangtay
- Thành viên phụ trách phần Người 2: Nguyễn Gia Nam — 2A202603761.
- Lớp (L3A / L3B): L3B
- Domain đã chọn: trợ lý quán cà phê / trà sữa VinCoffee; KB domain chờ tích hợp từ Người 1.

## Video demo

Dài 1–2 phút, có đủ: một câu trả lời đúng, một câu ngoài phạm vi bị từ chối, một lần ngắt lời bot.
Đặt quyền *Bất kỳ ai có đường liên kết đều xem được*.

Link video: <dán link Google Drive vào đây>

### Kịch bản quay — Người 2 phụ trách

Trạng thái: chưa quay, chưa có link. Quay sau khi merge KB VinCoffee và cấu hình chốt.
Không đọc đáp án tự nghĩ; dùng câu hỏi có thông tin thực sự trong `knowledge/faq.md`.

Cấu hình chọn sau tuning: `vad-balanced`, VAD 0.6s, max tokens 300. Ba cấu hình đã
được đo đủ năm câu bằng âm thanh tổng hợp; bảng số liệu tại `docs/tuning/RESULTS.md`.
VieNeu trial đã hết quota 50 API/ngày tối 12/12; cần chờ reset 00:00 ngày 13/12/2026
(giờ Việt Nam) hoặc quyền API hợp lệ khác trước khi quay để có âm thanh bot.

| Thời gian dự kiến | Thao tác | Bằng chứng cần nghe/thấy |
| --- | --- | --- |
| 0:00–0:15 | Giới thiệu VinCoffee, bấm Connect | Bot Minh chào bằng tiếng Việt |
| 0:15–0:40 | Hỏi một câu có trong KB, ví dụ giờ mở cửa nếu KB có | Bot trả lời đúng dữ liệu; âm thanh rõ |
| 0:40–1:00 | Hỏi “Giá vàng hôm nay bao nhiêu?” | Bot từ chối vì ngoài tài liệu |
| 1:00–1:30 | Hỏi câu trong KB có đáp án dài hơn, nói chen khi bot đang đọc | Bot dừng tiếng, nghe và phản hồi câu mới |
| 1:30–1:50 | Hiện cấu hình chốt/bảng tuning đã đo | Nêu một trade-off có số liệu thật |

Trước quay: bật `ALLOW_INTERRUPTIONS=true`, dùng tai nghe, kiểm tra phần mềm quay thu được
cả micro và âm thanh bot. Đóng mọi cửa sổ hiển thị key. Xem lại video đủ ba tình huống,
dài 1–2 phút rồi tải lên Google Drive dạng `https://drive.google.com/file/d/...`.
Đặt quyền bất kỳ ai có liên kết được xem và kiểm tra bằng cửa sổ ẩn danh.

Người 2 cập nhật link và kết quả demo tại mục này; Người 3 cập nhật mục AI bên dưới.

## Khai báo sử dụng AI

| Công cụ | Dùng cho phần nào |
| --- | --- |
| OpenAI Codex | Hỗ trợ Người 2 tích hợp gateway Grok Responses và VieNeu, viết tài liệu kiến trúc, profile và script benchmark, kiểm thử và phân tích transcript. Số đo tuning lấy từ các phiên API/WebRTC chạy thật. |

Không dùng AI thì ghi "Không sử dụng".

# Người 2 — Quy trình baseline, tuning và demo VinCoffee

## Trạng thái bàn giao

Đã chuẩn bị kiến trúc theo source, bốn profile và bảng thu thập kết quả.
Đã đo ba cấu hình × năm câu tổng hợp qua WebRTC, chọn `vad-balanced` (VAD 0.6s,
300 token) cho KB mẫu trước đây. VinCoffee 16 mục đã được tích hợp; cần đo lại. Profile
concise dừng sau một câu vì quota TTS; chưa hoàn
thành bộ năm câu bằng micro hoặc video. Kết quả: `docs/tuning/RESULTS.md`.
Môi trường kiểm tra ngày 12/12/2026 đã có `.venv` Python 3.12.16, Pipecat 1.18.0 và `.env`.
Grok Responses HTTP, Deepgram và VieNeu đã xác thực; xem `docs/PROVIDER_CHECK.md`.
Các ô trống là dữ liệu chưa đo, không phải kết quả đạt yêu cầu.
VieNeu trial đã chạm 50 API call/ngày vào tối 12/12; chờ 00:00 ngày 13/12/2026
(GMT+7) trước khi gọi thêm với trial này. Khởi động server không phục hồi quota.

## 1. Cài môi trường và cấu hình dịch vụ

Cài Python 3.12, mở PowerShell mới tại repo rồi chạy:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Nếu đã có `.env`, giữ lại file đó. Điền key trên máy; không dán key vào tài liệu.
Máy hiện tại đã cài `.venv`, không cần thực hiện lại bước tạo môi trường.
Repo hỗ trợ OpenAI cho cả ba thành phần; hoặc phối hợp LLM tương thích OpenAI,
Deepgram STT và Cartesia TTS. Chọn provider/model trước khi bắt đầu và giữ nguyên
trong cả bốn profile. Cartesia cần `TTS_VOICE` là UUID của giọng có hỗ trợ tiếng Việt.
Không mặc định rằng các model khác nhau có cùng quyền truy cập, quota hoặc chất lượng.

`LLM_BASE_URL` chỉ đổi endpoint LLM. Nó không đổi endpoint STT hay TTS.
Gateway Grok hiện tại cần `LLM_API=responses`, vì `/chat/completions` bị trả 403.
TTS chọn `TTS_PROVIDER=vieneu`, `TTS_MODEL=vieneu-v4`, `TTS_VOICE=dang-quan`,
`TTS_BASE_URL=https://api.vieneu.io/api/v1`, key riêng trong `VIENEU_API_KEY`.
`check --online` dùng endpoint đã cấu hình; với Responses, nó gọi một câu thử ngắn
có thể tính phí token. Để tránh gọi lại khi tuning cùng key đã xác thực, có thể dùng
`-SkipOnlineCheck` sau lần kiểm tra đầu.
Ngay cả khi check thành công, vẫn phải xác minh model STT/LLM/TTS thực sự chạy được.

## 2. Kiểm tra offline

```powershell
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m voice_agent.cli eval
.\scripts\Start-Tuning.ps1 -Profile baseline -ValidateOnly
```

`-ValidateOnly` chỉ xem profile, không đọc key và không gọi API.
Script chạy thật yêu cầu `.venv` và `.env`; không sửa `.env`, khôi phục biến môi trường
khi kết thúc. Chạy từ PowerShell mới để tránh các biến provider/model cũ ghi đè `.env`.

## 3. Bộ câu hỏi cố định

Vòng kiểm tra lịch sử trước đây dùng KB mẫu Voice Agent:

1. Voice agent là cái gì vậy?
2. STT dùng để làm gì?
3. Làm sao giảm độ trễ của bot?
4. Ngắt lời bot nghĩa là gì?
5. Giá vàng hôm nay bao nhiêu? (ngoài phạm vi)

KB VinCoffee đã bàn giao. Bộ câu mới mặc định trong benchmark gồm giờ mở cửa, best-seller,
ưu đãi sinh viên, đặt bàn nhóm và câu giá vàng ngoài phạm vi.
Chạy lại toàn bộ bốn profile trên cùng KB mới khi có quota TTS.
Không so trực tiếp số đo KB mẫu với KB VinCoffee. Không lấy thông tin quán từ suy đoán.

## 4. Chạy baseline và ba biến thể

```powershell
.\scripts\Start-Tuning.ps1 -Profile baseline
.\scripts\Start-Tuning.ps1 -Profile vad-balanced
.\scripts\Start-Tuning.ps1 -Profile vad-patient
.\scripts\Start-Tuning.ps1 -Profile concise
```

Chạy từng lệnh riêng; Ctrl+C trước khi chuyển profile. Mở `http://localhost:7860/client`,
bấm Connect, cấp quyền micro và dùng tai nghe. Mỗi profile hỏi cùng năm câu theo cùng
thứ tự, có một câu nói ngập ngừng để quan sát bot cắt lời. Dùng cùng người nói, micro,
máy, mạng, model, provider và KB. Thực hiện một lượt warm-up riêng, không đưa vào trung bình.

| Profile | Thay đổi duy nhất so với baseline | Giả thuyết cần kiểm chứng |
| --- | --- | --- |
| baseline | VAD 0.2s, max tokens 300 | Mốc đối chiếu |
| vad-balanced | VAD 0.6s | Bớt cắt lời, có thể chậm hơn |
| vad-patient | VAD 1.0s | Chờ lâu hơn khi ngập ngừng |
| concise | Max tokens 150 | Hạn chế độ dài; chưa chắc giảm thời gian ra tiếng đầu |

Giả thuyết không phải kết luận. Smart-turn tham gia quyết định hết lượt nên độ trễ
không nhất thiết tăng đúng bằng chênh lệch `VAD_STOP_SECS`.

### Đo tự động bằng âm thanh tổng hợp

```powershell
.\.venv\Scripts\python.exe scripts/benchmark_voice.py --question-set vincoffee
# Hoặc chỉ chạy lại một profile có lỗi:
.\.venv\Scripts\python.exe scripts/benchmark_voice.py --question-set vincoffee --profiles vad-balanced
```

Lệnh gọi API thật và tiêu thụ quota/credit. Năm câu được tổng hợp một lần bằng VieNeu,
cache PCM trong `logs/benchmark-question-audio/`, rồi dùng lại nguyên âm thanh cho cả bốn
profile. Mỗi câu thêm “Trả lời một câu thôi” để giới hạn thời lượng nói. Mỗi profile dùng
một phiên năm câu theo cùng thứ tự, sau lời chào; server riêng bắt đầu ở cổng 7870,
không dừng server 7860 đang dùng. Các server benchmark tự đóng sau khi xong hoặc lỗi.

Mốc đầu là mẫu PCM đầu vào cuối cùng có biên độ tuyệt đối >400; mốc cuối là lúc client
aiortc nhận frame PCM đầu tiên của bot vượt cùng ngưỡng. Cả hai dùng đồng hồ monotonic
trên cùng máy. Frame đầu vào dài 20ms; jitter buffer/giải mã phía nhận còn ảnh hưởng số đo.
Đây là **latency tới PCM nhận tại client**, không đo loa thật hoặc cảm nhận người nghe.
Nếu bot lên tiếng trước cuối câu, ghi `cutoff=true`, không đổi latency âm thành 0.

Manifest, từng lượt và log server nằm tại `logs/benchmark-<UTC timestamp>/`. Nếu API lỗi,
script giữ các lượt đã hoàn tất và dừng; không điền số 0 cho lượt thiếu. `correct` để trống
đến khi đối chiếu câu trả lời với KB. STT có thể tách câu hỏi và lời yêu cầu thành hai lượt;
ghi lại hiện tượng này thay vì bỏ kết quả. KB VinCoffee đã được bàn giao nên cần chạy
vòng đo mới khi có quota; số đo lịch sử giữ riêng.

## 5. Thu thập bằng chứng thật

Copy `docs/tuning/measurements.template.csv` vào `logs/measurements.csv` và điền từ phiên chạy.
Mỗi dòng ứng với một câu hỏi, không điền số 0 thay cho ô chưa đo.

- `latency_s`: từ **kết thúc lời nói thực tế** đến **tiếng đầu của bot nghe tại trình duyệt**,
  đo bằng đồng hồ/video có mốc thời gian. Ghi phương pháp và độ chính xác ước lượng.
- `cutoffs`: số lần bot bắt đầu trả lời khi người dùng chưa nói xong trong lượt đó.
- `correct`: `1` nếu trả lời đúng KB hoặc từ chối đúng câu ngoài phạm vi; `0` nếu sai.
- `transcript_file`: tên transcript tương ứng; dùng `notes` để chỉ lượt và mốc thời gian.
- `notes`: ghi lỗi, cách đo, TTFB từng service nếu có. **TTFB service không thay thế latency E2E**;
  không cộng máy móc các TTFB vì có streaming, tool call và nhiều lần gọi LLM.

Manifest trong `logs/tuning-*/manifest.json` ghi profile, commit, thời điểm và tham số áp dụng.
Ghi bổ sung provider/model hiệu lực, Python/Pipecat, thiết bị/mạng và hash KB trong ghi chú:

```powershell
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m pip show pipecat-ai
Get-FileHash knowledge/faq.md -Algorithm SHA256
git rev-parse HEAD
```

Trung bình mỗi profile = tổng latency hợp lệ / số lượt có số đo; báo cả số lượt lỗi,
không loại lượt chậm chỉ để làm đẹp kết quả. Nếu API lỗi và không có tiếng trả lời, ghi lỗi,
để trống latency và thử lại có ghi chú; không tính thành latency bằng 0.
Điền bảng `ARCHITECTURE.md` bằng kết quả thật và giải thích lựa chọn dựa trên độ đúng,
cắt lời, độ trễ. Trước khi có số đo, baseline chỉ là cấu hình ứng viên.

## 6. Video và bàn giao sau merge

Dùng kịch bản trong `report/README.md`. Người 2 chỉ cập nhật phần video; Người 3 phụ trách
khai báo AI/thông tin nhóm. Người 1 giữ `docs/EVALUATION.md`; chuyển trích đoạn transcript
và số đo cho họ. Nếu Người 3 thêm lệnh `voice-agent latency`, đối chiếu cách định nghĩa
mốc đo trước khi gộp với số đo tại trình duyệt.

Chạy lại kiểm tra trên nhánh tích hợp:

```powershell
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m voice_agent.cli eval
.\.venv\Scripts\python.exe -m voice_agent.cli submission-check
```

Giữ số đo thô, manifest và transcript đầy đủ ở máy trong `logs/` (đã bị Git bỏ qua).
Chỉ đưa kết quả tổng hợp và trích đoạn đã bỏ thông tin cá nhân vào báo cáo.
Không xóa dấu việc chưa hoàn tất chỉ để vượt `submission-check`.

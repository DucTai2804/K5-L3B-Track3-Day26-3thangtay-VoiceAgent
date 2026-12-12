# Đề xuất phân công nhóm 3 người — Day 26 Voice Agent

> **Mục tiêu thiết kế:** 3 thành viên làm việc **song song hoàn toàn (zero-blocking)** trong ~3 giờ đầu, chạm các file tách biệt để không bị xung đột Git (merge conflict), sau đó ghép nhánh và quay video demo ở 45 phút cuối.

---

## 1. Thông tin đã chốt của nhóm (Đọc trước khi tách nhánh)

Các thành viên khi `git pull origin main` về vui lòng làm theo đúng các thông tin đã chốt dưới đây và tạo nhánh riêng theo bảng ở Mục 2:

1. **Domain đã chọn:** **Trợ lý Quán Cà phê / Trà sữa (`VinCoffee`)**
   - Cấu hình `.env` thống nhất cho Agent:
     ```dotenv
     AGENT_NAME=Minh
     AGENT_PERSONA=Nhân viên tư vấn thân thiện, nói ngắn gọn, tự nhiên bằng tiếng Việt của quán VinCoffee.
     AGENT_GREETING=Xin chào, mình là Minh từ VinCoffee. Mình có thể giúp gì cho bạn hôm nay?
     ```
2. **Repo chung:** Dùng 1 repo duy nhất của nhóm (`K5-L3B-Track3-Day26-3thangtay-VoiceAgent`). Mỗi người tự tạo branch riêng để làm việc, **không push trực tiếp lên `main` trong lúc code**.
3. **Bài nâng cao (Bonus +10đ):** Chọn **Bài C: Đo latency tự động** (hoặc **Bài D: Xử lý im lặng & kết thúc hội thoại**) trong `docs/advanced/README.md` — không phụ thuộc vào nội dung `knowledge/faq.md`.
4. **API Key:** Mỗi người tự copy `.env.example` thành `.env` trên máy mình và điền API key cá nhân (tuyệt đối **không** commit `.env`).

---

## 2. Ma trận sở hữu file (Tránh xung đột Git)

| Thành viên | Branch gợi ý | File sở hữu chính | Tiêu chí chấm phụ trách (RUBRIC) |
| :--- | :--- | :--- | :--- |
| **Người 1** *(Knowledge & Grounding)* | `feat/kb-eval` | `knowledge/faq.md`<br>`eval/questions.json`<br>`docs/EVALUATION.md` | **Grounding (25đ)** + phần đánh giá giọng nói trong **Docs (15đ)** |
| **Người 2** *(Tuning & Architecture)* | `feat/tuning-arch` | `ARCHITECTURE.md`<br>Tham số `.env` chốt *(ghi vào `ARCHITECTURE.md`)*<br>Video demo + `report/README.md` (link video) | **Tuning có số liệu (20đ)** + **Demo end-to-end (25đ)** + **Architecture (15đ)** |
| **Người 3** *(Advanced, Code & CI)* | `feat/advanced-ci` | `src/voice_agent/*`<br>`tests/*`<br>`TEAM.md`, `report/README.md` (mục AI) | **Chất lượng repo & CI (15đ)** + **Bonus nâng cao (+10đ)** |

---

## 3. Chi tiết phần việc từng người (Không cần chờ nhau)

### Người 1: Domain, Knowledge Base & Đánh giá Grounding (CP2 + CP3 + CP5 phần giọng nói)
* **Vì sao không phải chờ ai?** Tự chủ hoàn toàn dữ liệu domain và bộ câu hỏi test trên máy cá nhân ngay từ phút thứ 5.
* **Nhiệm vụ:**
  1. **Xây dựng `knowledge/faq.md` (CP2):** Viết tối thiểu **15 mục** (`## Câu hỏi`), tối ưu từ khóa ở phần heading để retrieval khớp tốt.
  2. **Xây dựng `eval/questions.json` (CP3):** Viết tối thiểu **15 câu** (trong đó **≥ 3 câu ngoài phạm vi** có `"expect": null`), dùng văn nói, từ đồng nghĩa, câu không dấu.
  3. **Kiểm tra retrieval offline:** Chạy `voice-agent ask "<câu>"` và `voice-agent eval` cho tới khi đạt **≥ 80%**.
  4. **Đánh giá End-to-End bằng giọng nói (CP5):** Chạy `voice-agent run`, hỏi bằng giọng nói toàn bộ các câu trong `eval/questions.json`, lấy transcript thật từ `logs/transcript-*.jsonl`.
  5. **Hoàn thiện `docs/EVALUATION.md`:** Điền đủ mục 1 (kết quả `voice-agent eval`), mục 2 (bảng kết quả từng câu), mục 3 (tổng hợp), mục 4 (3 lỗi đáng chú ý & cách sửa) — đảm bảo **không còn `TODO`**.

---

### Người 2: Tuning, Latency & Tài liệu Kiến trúc (CP1 + CP4 + Architecture + Video Demo)
* **Vì sao không phải chờ ai?** Độ trễ pipeline (VAD, STT, LLM TTFB, TTS) và cơ chế ngắt lời (barge-in) phụ thuộc vào **tham số `.env`**, không phụ thuộc vào domain của `knowledge/faq.md`. Người 2 chạy thử nghiệm ngay trên `knowledge/faq.md` baseline có sẵn trong repo (10 mục).
* **Nhiệm vụ:**
  1. **Kiểm tra baseline (CP1):** Chạy `voice-agent check --online` và `voice-agent run`, hỏi 5 câu mẫu, ghi nhận các vấn đề ban đầu (latency, cắt lời, tiếng vọng…).
  2. **Thực hiện Tuning (CP4):** Thử nghiệm **ít nhất 3 cấu hình** `.env` khác nhau so với baseline (mỗi lần đổi 1 tham số: `VAD_STOP_SECS`, `LLM_MODEL`, `LLM_MAX_TOKENS`, `TTS_VOICE`/`TTS_SPEED`, `ALLOW_INTERRUPTIONS`…), hỏi cùng một bộ ≥ 5 câu, đọc `TTFB` từ log terminal để đo latency thực tế.
  3. **Hoàn thiện `ARCHITECTURE.md`:** Điền đầy đủ mục 1 (*System overview*), mục 2 (*Thành phần & cấu hình chốt*), mục 3 (*Grounding & an toàn*), mục 4 (*Bảng thí nghiệm tuning & kết luận*), mục 5 (*Failure policy*), mục 6 (*Reproducibility*) — đảm bảo **không còn `TODO`**.
  4. **Giai đoạn cuối (sau khi merge):** Kéo code đã merge (có KB mới của Người 1 + tính năng nâng cao của Người 3), quay **Video demo 1–2 phút** đủ 3 tình huống *(trả lời đúng, từ chối ngoài phạm vi, ngắt lời bot)*, upload Google Drive (quyền *Bất kỳ ai có liên kết đều xem được*) và dán link vào `report/README.md`.

---

### Người 3: Tính năng Nâng cao, Unit Test & Chất lượng Repo/CI (Bonus + Quality)
* **Vì sao không phải chờ ai?** Các bài nâng cao (C, D, B, A) can thiệp vào logic Python trong `src/voice_agent/` và `tests/`, hoạt động độc lập với nội dung `knowledge/faq.md` hay `eval/questions.json`.
* **Nhiệm vụ:**
  1. **Cài đặt 1 bài nâng cao (`docs/advanced/README.md`):**
     * *Gợi ý tốt nhất:* **Bài C (Đo latency tự động)** — viết Pipecat observer ghi `UserStoppedSpeakingFrame` & `BotStartedSpeakingFrame` vào JSONL + thêm lệnh `voice-agent latency`; hoặc **Bài D (Xử lý im lặng `on_user_turn_idle`)**.
     * Viết **unit test mới** trong `tests/` cho tính năng vừa thêm.
     * Đo số liệu **trước/sau** (để cập nhật vào `ARCHITECTURE.md` / `docs/EVALUATION.md` khi merge).
  2. **Đảm bảo chất lượng code & CI:** Chạy `ruff check .` và `pytest -q` xuyên suốt, đảm bảo không có warning/error hay lộ API key.
  3. **Quản lý hồ sơ nhóm:** Khởi tạo khung `TEAM.md` (bảng thành viên, vai trò) và `report/README.md` (bảng khai báo sử dụng AI, thông tin nhóm).
  4. **Tổng kiểm tra trước nộp:** Phụ trách ghép 3 nhánh về `main`, chạy `voice-agent submission-check` và xác nhận tab **Actions** trên GitHub xanh.

---

## 4. Lộ trình 4 giờ (240 phút)

| Thời gian | Người 1 (KB & Eval) | Người 2 (Tuning & Arch) | Người 3 (Advanced & CI) |
| :--- | :--- | :--- | :--- |
| **0:00 – 0:10** | Họp nhanh chốt Domain, Persona, tên Repo, bài Nâng cao | | |
| **0:10 – 1:10** | Viết `knowledge/faq.md` (≥ 15 mục) | Chạy baseline (CP1) + Thử nghiệm cấu hình 1 & 2 (CP4) | Code tính năng nâng cao trong `src/voice_agent/` |
| **1:10 – 2:00** | Viết `eval/questions.json` (≥ 15 câu) + `voice-agent eval` ≥ 80% | Thử nghiệm cấu hình 3 + Chốt cấu hình tối ưu | Viết `tests/` mới + Đo số liệu trước/sau + `pytest` / `ruff` |
| **2:00 – 2:50** | Hỏi bằng giọng nói đủ 15+ câu + Điền `docs/EVALUATION.md` | Hoàn thiện toàn bộ `ARCHITECTURE.md` | Chuẩn bị `TEAM.md`, `report/README.md` (mục AI) |
| **2:50 – 3:30** | **Merge 3 nhánh vào `main`** — Cập nhật số liệu nâng cao vào docs — Người 2 quay & up **Video demo** | | |
| **3:30 – 4:00** | Mỗi người tự điền mục cá nhân trong `TEAM.md` — Chạy `voice-agent submission-check` — **Cả 3 tự nộp link repo lên LMS** | | |

---

## 5. Checklist chốt trước khi nộp

- [ ] `ruff check .` và `pytest -q` pass 100%, tab **GitHub Actions** màu xanh.
- [ ] `voice-agent submission-check` báo **"Sẵn sàng nộp bài."**
- [ ] `TEAM.md` đã điền đủ bảng thành viên và 3 mục `## HoVaTen-MSSV`.
- [ ] `report/README.md` có link Google Drive mở được ở tab ẩn danh và đã khai báo sử dụng AI.
- [ ] Không có `.env`, API key, hoặc file ghi âm/video bị commit vào repo.
- [ ] **Cả 3 thành viên** đều tự nộp cùng một link repo lên LMS trước **23h59**.

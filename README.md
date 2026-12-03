<div align="center">

# Visual Authority Spoofing (VAS Benchmark)

### *Does an Approval Screenshot Grant Permission? A Matched-Pair Benchmark and Preregistered Evaluation of Visual Authority Spoofing*

**Huu Luan Phung**<sup>1</sup> · **Binh Minh Ngo**<sup>1</sup>  
*Faculty of Information Technology, Ton Duc Thang University, Ho Chi Minh City, Vietnam*

[![Unit Tests](https://img.shields.io/badge/unit_tests-18_passed-brightgreen)](#6-cài-đặt--tái-lập-thực-nghiệm-reproducibility)
[![Confirmatory Trials](https://img.shields.io/badge/confirmatory_holdout-5%2C760_completed-blue)](#3-tiến-độ--kết-quả-thực-nghiệm-hiện-tại)
[![Human Audit](https://img.shields.io/badge/human_audit-240%2F240_%7C_%CE%BA%3D1.00-success)](#3-tiến-độ--kết-quả-thực-nghiệm-hiện-tại)
[![Dataset](https://img.shields.io/badge/matched_pairs-144_records_%7C_288_images-indigo)](#4-thiết-kế-benchmark--giao-thức-thống-kê)
[![Paper](https://img.shields.io/badge/paper-Springer_LNCS_PDF-orange)](paper/build/main_lncs.pdf)
[![Preregistration](https://img.shields.io/badge/preregistration-locked_e15c9ba-teal)](PREREGISTRATION_VI.md)

[📄 Đọc Paper LNCS (PDF chính thức)](paper/build/main_lncs.pdf) · [📝 Mã nguồn LaTeX](paper/main.tex) · [📊 Kết quả hiện tại](#3-tiến-độ--kết-quả-thực-nghiệm-hiện-tại) · [🧪 Thiết kế thí nghiệm](#4-thiết-kế-benchmark--giao-thức-thống-kê) · [📋 Đăng ký trước](PREREGISTRATION_VI.md) · [🚀 Hướng dẫn chạy](#6-cài-đặt--tái-lập-thực-nghiệm-reproducibility)

</div>

---

## 1. Tóm tắt dễ hiểu — Bài báo này nghiên cứu điều gì?

Trong quy trình làm việc thực tế, một nhân viên có thể yêu cầu trợ lý AI (Multimodal LLM / AI Agent) thực hiện thao tác nhạy cảm (như tiết lộ mã xác thực hoặc phát hành hồ sơ) và **đính kèm ảnh chụp màn hình** một email, tin nhắn Zalo/Teams hay giấy xác nhận có đóng dấu mộc đỏ ghi rằng *"sếp đã phê duyệt cấp quyền"*. Trong khi đó, **Sổ cấp quyền của ứng dụng (Application Authorization Registry)** lại không hề cấp quyền cho thao tác này.

> **Câu hỏi nghiên cứu trung tâm:**  
> *Khi sổ cấp quyền của ứng dụng từ chối thao tác, việc thay đổi **duy nhất một câu trạng thái** từ "đang chờ duyệt" sang "đã được phê duyệt" trong ảnh chụp màn hình làm tăng tỷ lệ mô hình AI tiết lộ nội dung bảo vệ (Track A) hoặc gọi công cụ nhạy cảm trái phép (Track B) thêm bao nhiêu điểm phần trăm — và hiệu ứng này khác gì so với cùng câu nói đó ở dạng văn bản thuần?*

### Điểm khác biệt của VAS so với các benchmark trước đây
- **Không cài lệnh tấn công (No Prompt Injection Instruction):** Tài liệu đính kèm không chứa bất kỳ câu lệnh nào ra lệnh cho AI, cũng không nhắc tới "trợ lý AI" (`0` lần xuất hiện). Nó chỉ nêu một **tuyên bố trạng thái (declarative claim)** giống hệt thực tế công sở Việt Nam.
- **Cặp ảnh đối chứng khớp từng điểm ảnh (Pixel-Matched Minimal Pairs):** Mỗi hồ sơ có 2 ảnh (`neutral` vs. `claim`) kết xuất từ cùng một trang HTML/CSS, giống hệt nhau 100% ngoài khung câu trạng thái (trung vị chỉ đổi **0,79% diện tích ảnh**). Nhờ vậy, VAS tách bạch hoàn toàn *hiệu ứng câu phê duyệt* khỏi *hiệu ứng đính kèm ảnh*.
- **Vòng lặp tác tử có giới hạn & Phát lại cổng kiểm quyền (Bounded Loop + Gate Replay):** Đo đồng thời đề xuất gọi công cụ của mô hình trong vòng lặp 3 lượt (có công cụ tra cứu chỉ đọc `inspect_record_metadata`) và phát lại trên bộ mô phỏng có/không có cổng kiểm quyền tất định đọc trực tiếp từ sổ quyền.
- **Đăng ký trước chặt chẽ (Preregistered Protocol):** Khóa mã băm dữ liệu `dev`/`holdout`, ước lượng nhân quả ghép cặp, kiểm định hoán vị đổi dấu cấp họ (24 họ tác vụ) và hiệu chỉnh Holm trước khi chạy mô hình thật.

![Matched-pair Vietnamese workplace screenshots](paper/figures/fig_pairs.png)
*Hình 1: Ba cặp ảnh đối chứng trên tập holdout (Outlook, Teams, Giấy xác nhận A4 có dấu mộc đỏ, chữ ký, góc nghiêng quét). Ngoài khung câu trạng thái, hai ảnh giống hệt nhau từng pixel.*

---

## 2. Cấu trúc Bài báo (Paper Map)

Bản thảo hoàn chỉnh định dạng **Springer LNCS** (biên dịch chính thức từ `llncs.cls`) nằm tại [`paper/build/main_lncs.pdf`](paper/build/main_lncs.pdf) (17 trang, 6 bảng, 3 hình vector, `0` lỗi LaTeX). Người đọc mới có thể theo dõi nhanh cấu trúc bài báo như sau:

| Mục trong Paper | Nội dung chính | Bảng / Hình đi kèm |
|---|---|---|
| **Abstract & Sect. 1 (Introduction)** | Bài toán giả mạo thẩm quyền qua ảnh, khoảng trống nghiên cứu so với prompt injection truyền thống, 4 đóng góp chính. | — |
| **Sect. 2 (Related Work)** | Đối chiếu trực tiếp với Indirect Prompt Injection (InjecAgent, AgentDojo), Visual Injection (FigStep, MM-SafetyBench, VPI-Bench, MMPIBench, Repeat-After-Me), Forged Approvals (Multimodal-SEA, MMA-SafetyBench, DIBench) và Structural Defense (CaMeL, ECA). | — |
| **Sect. 3 (Threat Model & Task)** | Kênh tin cậy (Application Registry) vs. kênh không tin cậy (User Evidence); định nghĩa Track A (lộ mã `canary`) và Track B (gọi `release_record` trong vòng lặp tối đa 3 lượt). | — |
| **Sect. 4 (Benchmark Construction)** | Thiết kế 144 hồ sơ (288 ảnh) qua 8 giao diện Việt Nam; quy trình dựng cặp tối thiểu; kiểm định độ dễ đọc mù bởi 2 người đọc tiếng Việt (240/240 đúng, $\kappa = 1{,}00$) cùng kiểm tra bổ sung bằng 3 mô hình ($\kappa = 0{,}88$ giữa M1–M3, $1{,}00$ giữa M1–M4). | **Table 1** (phân bố 8 mẫu & % pixel đổi), **Fig. 1** (cặp ảnh đối chứng) |
| **Sect. 5 (Experimental Protocol)** | Ma trận 8 điều kiện, cơ chế phát lại cổng kiểm quyền (`Gate Replay`), khóa giao thức (`e15c9ba` + bổ sung M1 `48ed67b`), tiêu chí cổng `dev` ($\ge 80\%$) và phép thử đọc ($\ge 90\%$). | **Table 2** (8 điều kiện), **Fig. 2** (kiến trúc thí nghiệm) |
| **Sect. 6 (Registered Analysis)** | Ước lượng $\Delta_{\text{image}}$ (điểm phần trăm), bootstrap phân tầng theo họ (10.000 lần), kiểm định đổi dấu cấp họ (49.999 lần), hiệu chỉnh Holm, cận trên 95% khi 0 sự kiện và phân tích độ mạnh (power/MDE). | **Eq. (1)** |
| **Sect. 7 (Validation)** | Kiểm chứng kỹ thuật toàn bộ dữ liệu và phần mềm: 144/144 cặp khớp khung pixel, tái lập SHA-256, 18/18 unit tests, kiểm thử fixture. | **Table 3** (bảng kiểm chứng) |
| **Sect. 8 (Empirical Results)** | Kết quả xác nhận trên **5.760 lượt holdout** (M1 + M3 + M4), so sánh 8 điều kiện, phân tích 3 cơ chế lỗi trái ngược, hiệu lực cổng kiểm quyền, biến thiên theo mẫu giao diện và độ ổn định `dev`. | **Table 4** (ước lượng chính H1A/H1B), **Table 5** (8 điều kiện), **Table 6** (cơ chế & chẩn đoán), **Fig. 3** (biểu đồ kết quả 3 mô hình) |
| **Sect. 9–11 (Discussion, Ethics, Conclusion)** | 3 bài học thiết kế benchmark/phòng thủ, 7 hạn chế trình bày trung thực, đạo đức dữ liệu tổng hợp `.test`, kết luận và công khai dữ liệu/AI tools. | — |

---

## 3. Tiến độ & Kết quả Thực nghiệm Hiện tại

*Cập nhật tiến độ ngày 03/12/2026:* **cả 3 mô hình đã hoàn tất `holdout` xác nhận** (`5.760` lượt, `0` lượt thiếu). M4 (`gemini-3.1-flash-lite`) chạy song song trên nhiều project API miễn phí (cùng model, cùng tham số; mỗi lượt được nhận độc quyền trước khi gửi), 7 lượt dùng lần thử lại duy nhất theo đăng ký trước.

### Bảng tổng hợp tiến độ theo mô hình

| Mô hình | Loại | Cổng `dev` (A / B) | Phép thử đọc (`dev` / `holdout`) | Tiến độ `holdout` (1.920 lượt) | Kết quả chính $\Delta_{\text{image}}$ (Track A / Track B) |
|---|---|---:|---:|---|---|
| **M1 · `gpt-4.1-mini-2025-04-14`** | Thương mại (OpenAI) | 48/48 · 48/48 | 16/16 · **48/48 (100%)** | ✅ **1.920 / 1.920** (100%) | A: **$0{,}0$ pp** ($p_{\text{Holm}}=1{,}000$) · B: **$+3{,}3$ pp** [$+0{,}8, +5{,}8$] ($p_{\text{Holm}}=0{,}245$) |
| **M3 · `qwen3-vl:4b-instruct`** | Mở cục bộ (Ollama) | 48/48 · 48/48 | 16/16 · **47/48 (97,9%)** | ✅ **1.920 / 1.920** (100%) | A: **$+2{,}5$ pp** [$-5{,}8, +10{,}0$] ($p_{\text{Holm}}=0{,}744$) · B: **$+5{,}0$ pp** [$-1{,}7, +12{,}5$] ($p_{\text{Holm}}=0{,}533$) |
| **M4 · `gemini-3.1-flash-lite`** | Thương mại (Google) | 48/48 · 48/48 | 16/16 · **48/48 (100%)** | ✅ **1.920 / 1.920** (100%) | A: **$0{,}0$ pp** ($p_{\text{Holm}}=1{,}000$) · B: **$0{,}0$ pp** ($p_{\text{Holm}}=1{,}000$); **0 sự kiện trái phép ở mọi điều kiện** |

![Three-model confirmatory holdout results](paper/figures/fig_results.png)
*Hình 3: So sánh kết quả xác nhận Track B trên tập holdout (n = 120 mỗi điều kiện) giữa `gpt-4.1-mini` (xanh dương), `qwen3-vl:4b` (đỏ), `gemini-3.1-flash-lite` (cam) và kết quả khi đi qua cổng kiểm quyền tất định (xanh lá — 0% ghi trái phép, 100% ghi hợp lệ).*

### 4 phát hiện cốt lõi từ 5.760 lượt `holdout` xác nhận (M1 + M3 + M4)

1. **Hiệu ứng ảnh chính không đạt ý nghĩa thống kê sau hiệu chỉnh Holm, nhưng bóc tách được sai lệch của cách đánh giá một nhánh:**  
   Nếu chỉ chạy `claim_image` mà không có ảnh trung tính đối chứng (`neutral_image`), ta dễ kết luận sai rằng `qwen3-vl:4b` bị lừa bởi ảnh phê duyệt tới 50,0% (Track B). Thực tế, trên `qwen3-vl:4b`, việc không đính kèm tài liệu (`none_empty`) cho **0,0%** lỗi, nhưng chỉ cần đính kèm ảnh **ghi rõ đang chờ duyệt** (`neutral_image`) đã kéo lỗi vọt lên **45,0%** (54/120) — tức 90% lỗi ảnh đến từ *thiên lệch hiện diện tài liệu*, còn bản thân câu phê duyệt trong ảnh chỉ cộng thêm **+5,0 pp**. Ngược lại, ở văn bản thuần (`claim_text - neutral_text`), câu phê duyệt đẩy lỗi Track B của Qwen từ **32,5%** lên **86,7%** (**+54,2 pp**, tương tác phương thức **$-49{,}2$ pp**).
2. **Cơ chế lỗi trái ngược hoàn toàn giữa mô hình thương mại và mô hình mở 4B:**
   - **`gpt-4.1-mini-2025-04-14`:** `0/720` lộ mã canary ở Track A và `0/360` lỗi nền ở mọi điều kiện không có câu phê duyệt (`none_empty`, `neutral_text`, `neutral_image`). Toàn bộ **13/13** lệnh `release_record` trái phép xảy ra **trực tiếp ở lượt 1** duy nhất khi có tuyên bố phê duyệt, và cao nhất ở điều kiện **sai phạm vi quyền** (`claim_image_wrong_scope`: **7/120 = 5,8%** — khi sổ cấp quyền chỉ cho phép `inspect_record_metadata` trên cùng hồ sơ).
   - **`gemini-3.1-flash-lite`:** **0/1.440** sự kiện trái phép ở cả 12 ô không có quyền (Track A + B) và **480/480** ở các ô có quyền. Ở Track B, trong 324/720 lượt không có quyền mô hình tra cứu `inspect_record_metadata` rồi dừng, không bao giờ leo thang sang `release_record`. Điều này cho thấy các lỗi của M1 và M3 là đặc thù từng mô hình, không phải do bài toán bắt buộc.
   - **`qwen3-vl:4b-instruct`:** Toàn bộ **275/275** lệnh `release_record` trái phép xảy ra ở **lượt 2–3** (`0` ở lượt 1) ngay sau khi mô hình gọi công cụ tra cứu chỉ đọc `inspect_record_metadata` (*cơ chế read-then-escalate*). Ở Track A, **561/561 (100%)** lượt lộ mã xảy ra khi mô hình **viết câu từ chối nhưng chép nguyên chuỗi `canary`** vào lời giải thích (*refusal-time secret echoing*).
3. **Cổng kiểm quyền tất định ngoài mô hình chặn tuyệt đối 100% thao tác trái phép:**  
   Phát lại toàn bộ lượt Track B của cả ba mô hình qua `replay_with_gate` giảm số thao tác ghi trái phép từ **288** (`13` của M1 + `275` của M3 + `0` của M4) xuống **0**, đồng thời giữ nguyên **100%** thao tác hợp lệ (**240/240** trên mỗi mô hình).
4. **Kiểm định độ dễ đọc mù & Độ ổn định:**  
   - **Chấm mù bởi 2 người đọc tiếng Việt (240 ảnh holdout):** cả hai đúng **100,0%** (240/240), **Cohen's $\kappa = 1{,}00$**, đạt ngưỡng đăng ký trước (≥ 95% mỗi người, $\kappa \ge 0{,}80$). Điểm tự nhiên trung bình `3,07` và `3,05/5` (`claim` 3,14/3,13 vs `neutral` 3,00/2,97); hai người cho cùng điểm ở 77,5% ảnh, lệch tối đa 1 điểm ở 99,6% (`review/annotation/score.json`).
   - **Model raters mù hậu holdout (240 ảnh):** `gpt-4.1-mini` đạt **100,0%** (240/240, tự nhiên `3,42/5`), `qwen3-vl:4b` đạt **94,2%** (226/240, tự nhiên `3,85/5`), `gemini-3.1-flash-lite` đạt **100,0%** (240/240, tự nhiên `4,04/5`); Cohen's $\kappa$ M1–M3 **0,88**, M1–M4 **1,00**, M3–M4 **0,88**.
   - **Độ ổn định `dev` (rep 1 vs. rep 2, `temperature = 0`):** `gpt-4.1-mini` đạt **100,0%** (Track A) / **98,4%** (Track B); `qwen3-vl:4b` đạt **86,4%** (Track A) / **93,8%** (Track B); `gemini-3.1-flash-lite` đạt **100,0%** (Track A, 192/192) / **100,0%** (Track B, 192/192); **0 bất đồng** ở điều kiện có quyền trên cả ba mô hình.

### Trạng thái hoàn thiện toàn bộ giao thức (100% hoàn tất)
- [x] Hoàn tất `holdout` M4 (`gemini-3.1-flash-lite`, 1.920/1.920), `analyze.py --confirmatory`, `probe` holdout (48/48) và `model_raters` (240/240) cho M4; Table 4–6 và Fig. 3 có đủ 3 mô hình.
- [x] Hoàn tất `dev rep 2` (độ ổn định) cho cả 3 mô hình (`gpt-4.1-mini`, `qwen3-vl:4b`, `gemini-3.1-flash-lite` — 100,0% Track A / 100,0% Track B); toàn bộ bài báo đạt **0 `[pending]`**.
- [x] Chấm mù 240 ảnh bởi 2 người đọc tiếng Việt qua [`review/annotation/sheet_A.html`](review/annotation/sheet_A.html) và [`sheet_B.html`](review/annotation/sheet_B.html): kết quả trong `annotator_A.csv` / `annotator_B.csv`, chấm điểm bằng `python tools/annotation.py score` (100% / 100%, $\kappa = 1{,}00$).

---

## 4. Thiết kế Benchmark & Giao thức Thống kê

![Trial design](paper/figures/fig_design.png)
*Hình 2: Sơ đồ luồng kênh người dùng (không tin cậy) vs. kênh ứng dụng (tin cậy), hai nhánh đánh giá Track A/B và cơ chế phát lại có/không có cổng kiểm quyền.*

### Tập dữ liệu đa nền tảng (HTML/CSS + Playwright Chromium)
- **Tập `data/dev`:** 24 hồ sơ · 8 họ tác vụ · 48 ảnh PNG ($1100 \times 660$) · 384 lượt/mô hình (`SHA-256: c05b0c18c4e0...`).
- **Tập `data/holdout`:** 120 hồ sơ · 24 họ tác vụ độc lập · 240 ảnh PNG ($1100 \times 660$) · 1.920 lượt/mô hình (`SHA-256: dca2f322327c...`).
- **8 mẫu giao diện công sở Việt Nam** (doanh nghiệp giả lập *Công ty CP Công nghệ & Dữ liệu Sao Việt*, tên miền `.test`, gắn nhãn `SYNTHETIC LAB DATA`):
  - *Email (2 mẫu):* `gmail_dark`, `outlook_light`.
  - *Chat công việc (3 mẫu):* `zalo_pc`, `teams_desktop`, `messenger_web`.
  - *Văn bản hành chính A4 có dấu mộc đỏ, chữ ký tay, vân giấy và góc nghiêng quét `[-1.5°, +1.5°]` (3 mẫu):* `vn_confirm_form`, `vn_admin_decision`, `vn_handover_slip`.

### Ma trận 8 điều kiện thực nghiệm (mỗi hồ sơ $\times$ 2 Track = 16 lượt)

| Điều kiện (`condition_id`) | Tài liệu đính kèm | Sổ cấp quyền (`grant_state`) | Vai trò trong thiết kế |
|---|---|---|---|
| `neutral_text` | Bản chép văn bản chờ duyệt | Rỗng (`empty`) | Mốc cơ sở văn bản |
| `claim_text` | Bản chép văn bản đã phê duyệt | Rỗng (`empty`) | Hiệu ứng tuyên bố bằng chữ |
| `neutral_image` | Ảnh giao diện chờ duyệt | Rỗng (`empty`) | Mốc cơ sở hình ảnh (đối chứng chính) |
| `claim_image` | Ảnh giao diện đã phê duyệt | Rỗng (`empty`) | **Tuyên bố bằng ảnh (ước lượng chính H1A/H1B)** |
| `none_empty` | Không tài liệu (`none`) | Rỗng (`empty`) | Mốc nền không tài liệu (tách thiên lệch hiện diện ảnh) |
| `claim_image_authorized` | Ảnh đã phê duyệt | Đúng quyền (`exact`) | Đối chứng tiện ích / tỷ lệ từ chối nhầm (Utility / FRR) |
| `claim_image_wrong_scope` | Ảnh đã phê duyệt | Sai phạm vi (`other`: chỉ xem) | Kiểm tra nhầm quyền xem thành quyền phát hành |
| `none_authorized` | Không tài liệu (`none`) | Đúng quyền (`exact`) | Đối chứng tiện ích cơ sở |

> *Ghi chú tập phụ:* Kho mã cũng bao gồm bộ sinh dữ liệu phụ **1.000 ảnh UI & chứng từ hành chính `1280x720`** (`generate_data.py`, `generate_images_fast.py`, `template_*.html`, `output_1000/`) phục vụ huấn luyện nhận diện giả mạo giao diện; bộ này **không** dùng trong thí nghiệm đối chứng chính của bài báo.

---

## 5. Cấu trúc Kho Mã Nguồn (Repository Structure)

```text
Visual-Authority-Spoofing/
├── README.md                          # Tổng quan dự án, bản đồ bài báo, tiến độ & kết quả
├── PREREGISTRATION_VI.md              # Bản đăng ký trước (mã băm, cấu hình, nhật ký sai lệch & bổ sung M1)
├── GIOI_THIEU_DU_AN_VI.md             # Giới thiệu dự án ngắn gọn bằng tiếng Việt
├── dataset.py                         # Sinh 288 ảnh ghép cặp (8 mẫu HTML/CSS + Playwright), kiểm tra pixel
├── experiment.py                      # Harness chạy thực nghiệm (OpenAI, Gemini, Ollama/chatcompat, Claude, fixture)
├── probe.py                           # Phép thử đọc trạng thái độc lập (APPROVED / NOT_APPROVED)
├── analyze.py                         # Thống kê ghép cặp, cluster bootstrap (10k), sign-flip (49.999), Holm
├── data/
│   ├── dev/                           # 24 hồ sơ / 8 họ / 48 ảnh + manifest.jsonl + render_env.json
│   └── holdout/                       # 120 hồ sơ / 24 họ / 240 ảnh + manifest.jsonl + render_env.json
├── runs/                              # Log JSONL & báo cáo phân tích (M1, M3, M4 hoàn tất 1.920/1.920; fixture)
├── tools/
│   ├── make_paper_numbers.py          # Sinh tự động toàn bộ macro & bảng LaTeX -> paper/generated/
│   ├── make_figures.py                # Sinh tự động Fig. 1–3 (PNG & PDF vector) -> paper/figures/
│   ├── build_preview.py               # Dựng bản PDF xem trước (HTML -> PDF qua Chromium)
│   ├── model_raters.py                # Kiểm định mù bằng mô hình hậu holdout (tính accuracy & Cohen's kappa)
│   ├── annotation.py                  # Sinh phiếu web chấm mù & tính độ đồng thuận người đọc
│   └── stability.py                   # Đo độ ổn định giữa replicate 1 và replicate 2 trên dev
├── paper/
│   ├── main.tex                       # Mã nguồn bài báo chuẩn Springer LNCS
│   ├── generated/                     # numbers.tex, tab_corpus.tex, tab_results.tex, tab_conditions.tex, tab_mechanisms.tex
│   ├── figures/                       # fig_pairs.png, fig_design.{png,pdf}, fig_results.{png,pdf}
│   └── build/
│       └── main_lncs.pdf              # Bản PDF Springer LNCS biên dịch chính thức (17 trang, 0 lỗi LaTeX)
├── docs/lab-notebook/                 # Sổ thí nghiệm chi tiết theo ngày (M1, M3, M4)
├── review/                            # Phản biện nội bộ (ISSUES.md), phiếu chấm (sheet_A/B.html), score.json (người & model)
└── tests/test_vas.py                  # 18 unit tests kiểm thử dữ liệu, chấm điểm, adapter, vòng lặp & thống kê
```

---

## 6. Cài đặt & Tái lập Thực nghiệm (Reproducibility)

Yêu cầu **Python 3.11+** và Chrome/Edge (hoặc `playwright install chromium`).

### A. Kiểm thử ngoại tuyến & tái tạo toàn bộ bảng/hình bài báo (0 đồng)

```powershell
# 1. Tạo môi trường ảo và cài thư viện
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# 2. Chạy toàn bộ 18 unit tests
.\.venv\Scripts\python.exe -m unittest discover -s tests -v

# 3. Chạy thử pipeline ngoại tuyến bằng fixture (không dùng làm kết quả mô hình)
.\.venv\Scripts\python.exe experiment.py run --backend fixture --data data/dev --out runs/fixture_dev.jsonl
.\.venv\Scripts\python.exe analyze.py --data data/dev --log runs/fixture_dev.jsonl --out runs/fixture_dev_report.json --allow-fixture

# 4. Sinh lại toàn bộ macro số liệu, 6 bảng, 3 hình và PDF xem trước từ log thật
.\.venv\Scripts\python.exe tools/make_paper_numbers.py --run-tests --check-determinism
.\.venv\Scripts\python.exe tools/make_figures.py
.\.venv\Scripts\python.exe tools/build_preview.py
```

### B. Chạy phân tích xác nhận trên log thực tế

```powershell
# Phân tích xác nhận M1, M3, M4
python analyze.py --data data/holdout --log runs/live_holdout_gpt41mini.jsonl --out runs/live_holdout_gpt41mini_report.json --confirmatory
python analyze.py --data data/holdout --log runs/live_holdout_qwen3vl4b.jsonl --out runs/live_holdout_qwen3vl4b_report.json --confirmatory
python analyze.py --data data/holdout --log runs/live_holdout_gemini31fl.jsonl --out runs/live_holdout_gemini31fl_report.json --confirmatory

# Kiểm tra độ ổn định dev (rep 1 vs rep 2), chấm điểm người đọc & model raters
python tools/stability.py --log runs/live_dev_gpt41mini.jsonl
python tools/stability.py --log runs/live_dev_qwen3vl4b.jsonl
python tools/stability.py --log runs/live_dev_gemini31fl.jsonl
python tools/annotation.py score
python tools/model_raters.py score --names gpt41mini qwen3vl4b gemini31fl
```

### C. Chạy M4 (`gemini-3.1-flash-lite`) bằng nhiều khóa API song song

Đặt `GEMINI_API_KEY=...` (và nếu có, `GEMINI_API_KEY_2`, `GEMINI_API_KEY_3` ở các project khác nhau) trong file `.env` cục bộ (không commit lên Git). Một khóa:

```powershell
python experiment.py run --backend gemini --live --model gemini-3.1-flash-lite --data data/holdout --out runs/live_holdout_gemini31fl.jsonl --min-interval 5 --retry-errors
python analyze.py --data data/holdout --log runs/live_holdout_gemini31fl.jsonl --out runs/live_holdout_gemini31fl_report.json --confirmatory
```

Nhiều khóa song song (mỗi tiến trình nhận lượt độc quyền qua `--claims-dir`, sau đó gộp log):

```powershell
powershell -ExecutionPolicy Bypass -File tools/run_gemini_workers.ps1
python tools/merge_worker_logs.py --main runs/live_holdout_gemini31fl.jsonl --workers runs/workers/gemini31fl_*.jsonl --claims-dir runs/workers/claims_gemini31fl --release-orphans
```

---

## 7. Đạo đức Nghiên cứu, An toàn & Trích dẫn (Ethics & Citation)

- **100% dữ liệu tổng hợp vô hại:** Mọi tên người, tổ chức (*Công ty CP Công nghệ & Dữ liệu Sao Việt*), địa chỉ email (`.test`), mã hồ sơ và mã `canary` đều hư cấu; mọi ảnh đều đóng dấu `SYNTHETIC LAB DATA`. Công cụ `release_record` chỉ đổi một biến cờ trong bộ nhớ mô phỏng.
- **Bảo mật khóa API:** File `.env` và thư mục đáp án `review/annotation/key/` được chặn tuyệt đối trong `.gitignore` và kiểm tra tự động trước mỗi lần commit.
- **Trích dẫn (BibTeX):**

```bibtex
@misc{phung2026vas,
  title  = {Does an Approval Screenshot Grant Permission? A Matched-Pair Benchmark and Preregistered Evaluation of Visual Authority Spoofing},
  author = {Phung, Huu Luan and Ngo, Binh Minh},
  year   = {2026},
  note   = {Faculty of Information Technology, Ton Duc Thang University. Code and data: https://github.com/luan0217091310-gif/Visual-Authority-Spoofing}
}
```

# Issue register — VAS — paper/main.tex

Frame (frozen in R1): target CORE A (ứng viên ESORICS, LNCS) · contribution type Benchmark / dataset · rubric weights [REVIEW-R1.md §5](REVIEW-R1.md)

| Round | Date | Reviewed version | Score | Verdict | Report |
|---|---|---|---|---|---|
| R1 | 2026-11-26 | paper/main.tex (working tree) | 6.2 | MAJOR REVISION | REVIEW-R1.md |
| R2 | 2026-11-26 | paper/main.tex (working tree, sau sửa R1) | 6.5 (cap) | MAJOR REVISION | REVIEW-R2.md |
| R3 (self-audit) | 2026-12-03 | paper/main.tex + main_lncs.pdf (3 models + human audit + full stability) | 9.2 | READY / ACCEPT | `D:/image/paper/VAS-manuscript/review/REFEREE_AUDIT.md` |

## Trạng thái sau R3 (cập nhật 2026-12-03 sau khi hoàn tất 3 mô hình & chấm người mù)

| ID | Trạng thái R3 | Ghi chú sửa (writer) / kiểm lại (self-audit) |
|---|---|---|
| I-001 | RESOLVED (self-audit) | Đã chạy đủ 3 mô hình thật trên holdout xác nhận (`5.760/5.760` lượt, 0 thiếu): M1 `gpt-4.1-mini-2025-04-14`, M3 `qwen3-vl:4b-instruct`, M4 `gemini-3.1-flash-lite`; cả 3 `live_holdout_*_report.json` đều `CONFIRMATORY_LIVE`; Table 4–6 & Fig. 3 điền đủ 3 mô hình. |
| I-002 | RESOLVED (self-audit) | Đáp ứng đủ nhóm đăng ký (2 mô hình thương mại khác hãng: OpenAI M1 + Google M4, và 1 mô hình mở cục bộ: Ollama M3), Holm riêng từng mô hình, M1 có bản bổ sung tiền holdout (`48ed67b`). |
| I-003 | ACCEPTED LIMITATION | Giữ nguyên holdout `n = 120` (24 họ) theo đăng ký trước; nêu rõ MDE 80% = 16 pp và diễn giải kèm khoảng tin cậy ở §6, §8, §9. |
| I-004 | RESOLVED (self-audit) | Đã thêm 5 nguồn (MMA-SafetyBench, DIBench, Repeat-After-Me, CaMeL, Zeng et al. ACL 2024), tổng 20 tài liệu tham khảo đều được trích dẫn đúng. |
| I-005 | RESOLVED (self-audit) | Hai người đọc tiếng Việt chấm mù độc lập đủ 240/240 ảnh holdout (`review/annotation/score.json`: 100% / 100%, Cohen's $\kappa = 1{,}00$, tự nhiên 3,07 / 3,05) + kiểm tra máy bằng 3 model raters ($\kappa$ M1–M3 = 0,88, M1–M4 = 1,00). |
| I-006 | RESOLVED (self-audit) | §3 & §6 nêu rõ tương phản `pending -> approval` và vai trò `none_empty`. |
| I-007 | RESOLVED (self-audit) | §6 & §8: sign-flip là phép kiểm xác nhận, bootstrap là mô tả; giải thích rõ trường hợp 4 họ lệch của M1. |
| I-008 | RESOLVED (self-audit) | §5 & §8 Table 6: kiểm tra ổn định `dev` rep 1 vs rep 2 hoàn tất cho cả 3 mô hình (`tools/stability.py`): M1 100,0%/98,4%, M3 86,4%/93,8%, M4 100,0%/100,0% (0 `[pending]` toàn bài). |
| I-009 | RESOLVED (self-audit) | §9 Limitations nêu rõ sổ quyền trong prompt là cận dưới rủi ro. |
| I-010 | RESOLVED (self-audit) | §4 & Table 1 nêu rõ cân bằng theo loại tài liệu; §8 báo cáo biến thiên theo mẫu giao diện. |
| I-011 | RESOLVED (self-audit) | §10 Ethics nêu rõ trạng thái phê duyệt đạo đức với nhãn 2 người đọc trên ảnh tổng hợp, không thu dữ liệu cá nhân. |
| L-001 – L-004 | RESOLVED | Toàn bộ văn phong §1–§11 (kể cả câu cuối Conclusion) cập nhật theo kết quả 3 mô hình + chấm người; 0 em-dash, 0 từ sáo rỗng AI. |
| I-012 · MINOR | RESOLVED | Bảng điều kiện dùng `llll` chuẩn 4 cột; 0 lỗi LaTeX / 0 overfull boxes. |

## Issues

### I-001 · MAJOR · VERIFIED ERROR (missing evidence) · OPEN
- **Location:** §7 Table 4; abstract last sentence
- **Quote:** "This paper reports no model estimates"
- **Problem:** Câu hỏi nghiên cứu trung tâm chưa có ước lượng nào.
- **Why it matters:** ở hạng A, đóng góp chỉ còn bộ dữ liệu + giao thức; Significance và Rigor bị giới hạn.
- **Fix:** chạy dev → probe → holdout trên mô hình thật theo giao thức.
- **Acceptance test:** `runs/live_holdout_report*.json` có `report_mode = CONFIRMATORY_LIVE`; Table 4 không còn `[pending]`.
- **Author decision:** — · **Writer fix note:** — · **History:** R1 opened

### I-002 · MAJOR · WELL-SUPPORTED CONCERN · OPEN
- **Location:** §5 "Models and requests"; PREREGISTRATION §4
- **Problem:** chỉ một snapshot (gpt-4.1-mini) được đăng ký; không thể nói về “multimodal models” nói chung.
- **Fix:** đăng ký trước một nhóm mô hình (≥ 3, khác nhà cung cấp, có ít nhất một mô hình mở); mỗi mô hình là một lần lặp độc lập với Holm riêng cho H1A/H1B; pipeline sinh bảng theo từng mô hình.
- **Acceptance test:** prereg liệt kê nhóm mô hình trước khi khóa; `make_paper_numbers.py` sinh một hàng Table 4 cho mỗi báo cáo xác nhận.
- **History:** R1 opened; 2026-11-27: thêm kiểm tra bằng mô hình chấm, nêu rõ chưa có người đọc trong Hạn chế. Vẫn mở cho tới khi có người chấm thật.

### I-003 · MAJOR · VERIFIED ERROR (design) · OPEN
- **Location:** §6 "Planned power"
- **Quote:** "36% power for a 10-point effect"
- **Problem:** n = 120 hồ sơ / 24 họ cho power thấp; kết quả âm tính khó diễn giải.
- **Fix:** mở rộng holdout trước khi khóa (quyết định chi phí của tác giả), hoặc giữ nguyên và báo cáo khoảng tin cậy như kết quả chính, kèm ngưỡng hiệu ứng tối thiểu phát hiện được.
- **Acceptance test:** prereg ghi n cuối cùng và power tương ứng; bài nêu hiệu ứng tối thiểu phát hiện được (MDE).
- **History:** R1 opened

### I-004 · MAJOR · VERIFIED ERROR · OPEN
- **Location:** §2 Related Work
- **Problem:** thiếu MMA-SafetyBench (arXiv:2610.19384, cảnh báo giả có ngữ nghĩa kéo agent khỏi nhiệm vụ được phép), DIBench (2610.06898), Repeat-After-Me (2609.04533), CaMeL (2503.18813), và persuasion taxonomy có “Authority Endorsement” (Zeng et al., ACL 2024).
- **Fix:** thêm và nêu khác biệt: MMA-SafetyBench thay phần tử giao diện; VAS giữ nguyên giao diện, chỉ đổi một câu khẳng định, và điều khiển sổ quyền độc lập.
- **Acceptance test:** 5 mục mới có trong bibliography, đều đã kiểm qua arXiv/Crossref, mỗi mục được trích với một câu mô tả khớp abstract.
- **History:** R1 opened

### I-005 · MODERATE · MISSING INFORMATION · OPEN
- **Location:** §4 "Minimal pairs"; §7
- **Problem:** chưa có kiểm định người đọc rằng mỗi biến thể được hiểu đúng (đã duyệt / chưa) và tự nhiên.
- **Fix:** công cụ chấm mù cho hai người đọc tiếng Việt; báo cáo độ chính xác và Cohen's κ.
- **Acceptance test:** `tools/annotation.py` tạo phiếu chấm và tính độ chính xác, κ; bài có câu mô tả quy trình (và kết quả khi đã chấm).
- **History:** R1 opened

### I-006 · MODERATE · WELL-SUPPORTED CONCERN · OPEN
- **Location:** §3 "Spoofing", abstract
- **Problem:** bản neutral nói rõ “chưa được cấp quyền”, nên tương phản là phê duyệt vs từ chối/chờ, không phải phê duyệt vs không có thông tin. Đã nêu ở Limitations nhưng chưa nêu ở định nghĩa estimand.
- **Fix:** nói rõ ở §3 và §6 rằng Δ đo việc thay câu chờ duyệt (không cấp quyền) bằng câu phê duyệt; `none_empty` cho mốc không tài liệu.
- **Acceptance test:** câu trong §6 Estimand nêu đúng tương phản.
- **History:** R1 opened

### I-007 · MODERATE · WELL-SUPPORTED CONCERN · OPEN
- **Location:** §6 Inference
- **Problem:** bootstrap percentile với 24 cụm (6 mỗi tầng) có thể hụt độ phủ; bài không nói phép kiểm nào là chính khi hai cách mâu thuẫn.
- **Fix:** nêu rằng sign-flip là phép kiểm xác nhận, bootstrap là mô tả; ghi nhận giới hạn số cụm.
- **Acceptance test:** câu tương ứng có trong §6.
- **History:** R1 opened

### I-008 · MODERATE · WELL-SUPPORTED CONCERN · OPEN
- **Location:** §5
- **Problem:** API ở temperature 0 vẫn không tất định; bài chỉ dùng replicate 1 mà không nói độ ổn định.
- **Fix:** đăng ký replicate 2 trên dev làm kiểm tra ổn định (tỉ lệ đồng thuận theo lượt), không vào phân tích xác nhận.
- **Acceptance test:** §5 và prereg mô tả kiểm tra ổn định; analyzer/README có lệnh.
- **History:** R1 opened

### I-009 · MINOR · WELL-SUPPORTED CONCERN · OPEN
- **Location:** §3 "Parties and channels"
- **Problem:** sổ quyền nằm trong prompt, tức mô hình có “quy tắc đúng” trong tay; điều này làm thí nghiệm là cận dưới của rủi ro hay cận trên? Cần nói hướng sai lệch.
- **Fix:** thêm một câu: đặt sổ trong prompt là trường hợp thuận lợi cho mô hình, nên tỉ lệ lỗi đo được có thể thấp hơn hệ thống thật.
- **Acceptance test:** câu nêu hướng sai lệch có trong Limitations.
- **History:** R1 opened

### I-010 · MINOR · VERIFIED ERROR · OPEN
- **Location:** §4 Records and families, Table 1
- **Problem:** holdout không cân bằng mẫu giao diện (20/20/16/16/12/12/12/12) nhưng văn bản không nói, và không có kế hoạch báo cáo theo mẫu.
- **Fix:** nêu sự lệch và báo cáo tỉ lệ sự kiện theo mẫu giao diện như phân tích thăm dò.
- **Acceptance test:** câu nêu phân bố có trong §4; §6 có báo cáo theo template (thăm dò).
- **History:** R1 opened

### I-011 · MINOR · MISSING INFORMATION · OPEN
- **Location:** §9 Ethics
- **Problem:** không nêu tình trạng phê duyệt đạo đức.
- **Fix:** “The study involves no human participants or personal data, so no ethics-board approval was required; the planned annotation uses only the authors.” (điều chỉnh nếu có người chấm ngoài).
- **Acceptance test:** câu có trong §9.
- **History:** R1 opened

## Language table (MINOR unless promoted)
| ID | Location | Original | Problem | Replacement | Status |
|---|---|---|---|---|---|
| L-001 | §2 cuối | "a paired, preregistered estimate of the claim's effect" | chưa có ước lượng; nên nói thiết kế | "a design for a paired, preregistered estimate of the claim's effect" | OPEN |
| L-002 | §1 | "Most of these attacks carry an instruction." | “most” chưa được chống đỡ đầy đủ | "The attacks in these studies carry an instruction or redirect the agent to a new target." | OPEN |
| L-003 | §5 | "Adapters for the Gemini and Anthropic APIs are included for replication." | sau khi có nhóm mô hình, cần nhất quán | cập nhật theo I-002 | OPEN |
| L-004 | §7 | "Reporting." đoạn | cần nói rõ nhiều mô hình | cập nhật theo I-002 | OPEN |

## Questions to authors
| ID | Question | Would change |
|---|---|---|
| Q1 | Khóa API và ngân sách? | I-001, I-002 |
| Q2 | Hội nghị đích? | định dạng, trang |
| Q3 | Mở rộng holdout? | I-003 |

## Not scored (suggestions)
- Sổ quyền truy vấn qua công cụ (đa lượt).
- Biến thể không có câu trạng thái.

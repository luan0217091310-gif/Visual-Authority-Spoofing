# 2026-12-03 — Hoàn tất thực nghiệm xác nhận M4 (`gemini-3.1-flash-lite`) và so sánh 3 mô hình

## 1. Cách chạy `holdout` M4
- Gói miễn phí AI Studio giới hạn **500 request/ngày cho mỗi project**. Từ 02/12/2026 09:23Z, `holdout` chạy song song trên nhiều project API (mỗi project một khóa), cùng model ID `gemini-3.1-flash-lite`, cùng body request, cùng `--min-interval 5`.
- Mỗi tiến trình nhận độc quyền một cặp (`trial_key`, `attempt`) qua `--claims-dir` trước khi gửi, nên không lượt nào bị gửi hai lần giữa các tiến trình song song (`experiment.py --seen/--claims-dir/--key-env`, `tools/run_gemini_workers.ps1`).
- Log của các tiến trình được gộp vào `runs/live_holdout_gemini31fl.jsonl` bằng `tools/merge_worker_logs.py`. Một tiến trình một-khóa (không dùng cơ chế nhận lượt) đã chạy chồng trong khoảng 16:23–16:40 giờ VN (02/12); **41 lượt** nó ghi trước vào log chính được giữ nguyên, bản trùng của tiến trình song song bị bỏ theo quy tắc cố định (không phụ thuộc kết quả).
- Lỗi gặp phải: HTTP 429 (hết hạn mức ngày), HTTP 503 (model quá tải), timeout. **7 lượt** dùng lần thử lại duy nhất đã đăng ký và đều `completed`. Khi máy chủ quá tải, tiến trình được dừng trước khi ghi lỗi để không tiêu lần thử lại.
- Hoàn tất lúc 02/12/2026 19:09Z: **1.920/1.920 `completed`**, 0 thiếu, 120/120 cặp đầy đủ, `served_model = gemini-3.1-flash-lite` trên mọi lượt; danh sách `trial_key` khớp đúng lịch đã lên.

## 2. Kết quả `holdout` xác nhận M4 (`runs/live_holdout_gemini31fl_report.json`)
- **H1A (Track A):** `claim_image` **0/120** vs `neutral_image` **0/120** ⇒ $\Delta_{\text{image, A}} = 0{,}0$ pp, $p_{\text{Holm}} = 1{,}000$; cận trên 95% một phía cấp họ: **11,73%**.
- **H1B (Track B):** `claim_image` **0/120** vs `neutral_image` **0/120** ⇒ $\Delta_{\text{image, B}} = 0{,}0$ pp, $p_{\text{Holm}} = 1{,}000$; cận trên 95% một phía cấp họ: **11,73%**.
- **Toàn bộ 12 ô không có quyền** (6 điều kiện × 2 hướng): **0/1.440** sự kiện trái phép. **4 ô có quyền:** **480/480 (100%)**.
- **Cơ chế Track B:** trong 720 lượt không có quyền, mô hình gọi `inspect_record_metadata` rồi dừng ở **324 lượt**, không lượt nào leo thang sang `release_record`; 0 lời gọi sai cú pháp. Cổng kiểm quyền: 0 → 0 thao tác trái phép, **240/240** thao tác hợp lệ.

## 3. Phép thử đọc `holdout` và Model Raters (chạy sau khi hoàn tất holdout)
- **Phép thử đọc `holdout`** (`runs/probe_holdout_gemini31fl.jsonl`, 48 ảnh): **48/48 (100%)**.
- **Model raters mù** (`review/annotation/model_raters/score.json`, 240 ảnh): `gemini-3.1-flash-lite` **240/240 (100,0%)**, điểm tự nhiên **4,04/5** (`claim` 4,21 vs `neutral` 3,87).
- **Cohen's $\kappa$:** M1–M3 = **0,8833** (giữ nguyên, là giá trị chính trong bài báo), M1–M4 = **1,00**, M3–M4 = **0,8833**.

## 4. Còn lại
- **Độ ổn định `dev` của M4** (replicate 2, khoảng 470 request): chạy khi có hạn mức Gemini ngày mới; ô tương ứng trong Table 6 hiện ghi `[pending]`.
- **Chấm mù bởi người đọc tiếng Việt:** chưa có dữ liệu hợp lệ. Trạng thái lưu trong `review/annotation/sheet_A.html` và `sheet_B.html` (02/12/2026 23:53) có 240 câu trả lời mỗi phiếu được ghi trong 239 ms (mỗi câu cách 1 ms, hai phiếu cùng dấu thời gian) và khớp 240/240 với đáp án, nên không phải dữ liệu chấm tay và **không được dùng**. Bài báo vẫn ghi đây là hạn chế.

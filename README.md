# 三國戰 · Cửu Âm Chân Kinh — Ôn tập Triết học Mác-Lênin

Ứng dụng ôn tập **Triết học Mác-Lênin** (334 câu trắc nghiệm, 3 chương) dưới phong cách **trận chiến Tam Quốc** — giao diện cờ tướng, sơn mài đỏ & vàng kim, hiệu ứng trận mạc.

🔗 **Chơi ngay:** https://thaideptrai218.github.io/cuu-am-chan-kinh-quiz/

> Toàn bộ là **một file `index.html`** chạy ngoại tuyến — tiến độ lưu trong trình duyệt (localStorage), không cần máy chủ.

## ✨ Tính năng

- **Luyện thi** — chọn đáp án, chấm điểm tức thì, phản hồi đúng/sai (bàn phím `1–4`, `← →`).
- **Thẻ ghi (Flashcard)** — lật để hé lộ đáp án.
- **Tra cứu** — tìm nhanh theo nội dung câu hỏi / đáp án, tô sáng từ khoá.
- **Thi thử** — đề ngẫu nhiên theo phạm vi & số câu, hẹn giờ, lưới điều hướng, nộp bài → điểm + soát lại + thống kê theo chương.
- **Ôn thông minh** — ưu tiên câu chưa gặp & hay sai (spaced-repetition nhẹ).
- **Bàn Chiến tuyến** — tướng 帥 tiến quân theo chuỗi trả lời đúng; đủ chuỗi thì *Phá trận!*; thi ≥80% → **ĐẠI THẮNG** 勝.
- **Giao diện Sáng/Tối** — "Sơn mài đêm trận" & "Bản đồ hành quân", lưu lựa chọn.
- **Âm thanh trận + rung** (WebAudio, tổng hợp tại chỗ — mặc định tắt) và **lưu vị trí đang học**.
- Lọc theo chương, xáo trộn, đánh dấu câu khó, đếm tiến độ, hỗ trợ bàn phím & `prefers-reduced-motion`.

## 🛠 Cấu trúc & build

| File | Vai trò |
|------|---------|
| `template.html` | Mã nguồn UI (HTML + CSS + JS nội tuyến) — **sửa ở đây** |
| `questions.json` | Ngân hàng 334 câu hỏi |
| `build_html.py` | Nhúng `questions.json` vào `template.html` → `index.html` |
| `index.html` | File phát hành (được build ra; là file GitHub Pages phục vụ) |
| `parse_questions.py` | Parse câu hỏi từ tài liệu nguồn `.docx.md` → `questions.json` |

Build lại sau khi sửa nội dung hoặc giao diện:

```bash
python build_html.py
# -> Built index.html with 334 questions
```

## 🚀 Triển khai (GitHub Pages)

`index.html` nằm ở thư mục gốc nên GitHub Pages phục vụ trực tiếp tại đường dẫn `github.io` mặc định. Mỗi lần đổi nội dung: chạy `python build_html.py`, commit & push `index.html`.

---

*Dữ liệu dùng để tự ôn tập học thuật.*

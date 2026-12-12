# Báo cáo nộp bài

## Người nộp

- Họ tên: NguyenSonTung
- MSSV: 2A202603658
- Lớp: L3A
- Domain: Hỏi đáp về cách hoạt động và vận hành voice agent chạy local trong repo này

## Video demo

Chưa có video demo hoặc link Google Drive. Bài nộp chưa đáp ứng phần video 1–2 phút gồm câu trả lời đúng, câu ngoài phạm vi và một lần ngắt lời. Không điền link giả.

Trong video cần quay màn hình trình duyệt tại `http://localhost:7860/client` và thu cả tiếng micro lẫn tiếng bot. Trước khi quay, mở `run-local-llm.ps1` và chạy `voice-agent run`, sau đó bấm **Connect**. Một kịch bản ngắn:

1. Hỏi “Dự án dùng mô hình nhận dạng tiếng Việt nào?” và để bot trả lời dựa trên FAQ.
2. Hỏi “Giá vàng hôm nay bao nhiêu?” và để bot từ chối vì ngoài phạm vi tài liệu.
3. Hỏi một câu làm bot nói đủ dài, chẳng hạn “Pipeline cascade hoạt động như thế nào?”, rồi nói chen một câu mới khi bot đang trả lời để thể hiện chức năng ngắt lời.

Đảm bảo `ALLOW_INTERRUPTIONS=true` và dùng tai nghe nếu loa dễ bị micro thu lại. Sau khi quay, tải video lên Google Drive với quyền “Bất kỳ ai có đường liên kết đều xem được”. Link cần có dạng `https://drive.google.com/file/d/...` để điền vào đây.

## Khai báo sử dụng AI

| Công cụ | Dùng cho phần nào |
| --- | --- |
| OpenAI Codex | Hỗ trợ viết mã tích hợp model local, mở rộng knowledge base và bộ câu hỏi, kiểm tra code, biên soạn tài liệu kiến trúc và đánh giá. Kết quả đo được ghi từ lệnh chạy thật; các phần chưa đo được đánh dấu rõ. |

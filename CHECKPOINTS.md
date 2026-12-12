# Checkpoints — Day 26 Voice Agent

Tổng thời lượng: **4 giờ (240 phút)**.

| Checkpoint | Nội dung | Thời gian |
| --- | --- | ---: |
| CP1 | Cài đặt và chạy baseline | 30 phút |
| CP2 | Chọn domain, viết knowledge base | 60 phút |
| CP3 | Viết bộ đánh giá | 40 phút |
| CP4 | Tuning | 60 phút |
| CP5 | Đánh giá bằng giọng nói và nộp bài | 50 phút |

Bài nâng cao trong [`docs/advanced/`](docs/advanced/README.md) là phần tuỳ chọn, làm sau CP5.

## CP1 — Cài đặt và chạy baseline (30 phút)

- **Làm gì:** cài đặt theo [`README.md`](README.md) mục 1–2, chọn provider local trong `.env`, chạy agent
  và hỏi 5 câu.
- **Sản phẩm:** agent trả lời được bằng giọng nói; ghi chú các vấn đề quan sát được.
- **Cần hiểu:** một lượt hỏi đáp đi qua VAD → STT → LLM → tool → TTS thế nào.
- **Tự kiểm tra:** `voice-agent check` báo các model local có mặt; `voice-agent run` rồi mở
  <http://localhost:7860/client> nghe được bot trả lời.

## CP2 — Chọn domain, viết knowledge base (60 phút)

- **Làm gì:** thay `knowledge/faq.md` bằng tài liệu thật của một domain; đổi `AGENT_NAME`,
  `AGENT_PERSONA`, `AGENT_GREETING`.
- **Sản phẩm:** `knowledge/faq.md` có ít nhất 15 mục.
- **Cần hiểu:** vì sao agent chỉ được trả lời dựa trên tài liệu; cách đặt heading ảnh hưởng đến
  kết quả tìm kiếm (xem [`docs/examples/`](docs/examples/README.md)).
- **Tự kiểm tra:** `voice-agent ask "<câu hỏi của bạn>"` trả về đúng mục.

## CP3 — Viết bộ đánh giá (40 phút)

- **Làm gì:** viết lại `eval/questions.json`, diễn đạt khác heading (đồng nghĩa, không dấu, văn nói).
- **Sản phẩm:** ít nhất 15 câu, trong đó ít nhất 3 câu ngoài phạm vi (`"expect": null`).
- **Cần hiểu:** retrieval accuracy đo cái gì; `KB_MIN_SCORE` quyết định "tìm thấy" hay không.
- **Tự kiểm tra:** `voice-agent eval` đạt ≥ 80%.

## CP4 — Tuning (60 phút)

- **Làm gì:** thử ít nhất 3 cấu hình (VAD, model, voice, max tokens…), mỗi cấu hình hỏi cùng ≥ 5
  câu. Tham khảo [`docs/02-tuning.md`](docs/02-tuning.md).
- **Sản phẩm:** bảng ở `ARCHITECTURE.md` mục 4 và kết luận chọn cấu hình nào.
- **Cần hiểu:** trade-off giữa độ trễ, chất lượng và việc bị cắt lời.
- **Tự kiểm tra:** mục 4 không còn `TODO`, mọi số đều đo từ lần chạy thật.

## CP5 — Đánh giá bằng giọng nói và nộp bài (50 phút)

- **Làm gì:** hỏi bằng giọng nói đủ bộ câu hỏi, điền `docs/EVALUATION.md` từ transcript trong
  `logs/`, hoàn thiện `ARCHITECTURE.md`, quay video demo, nộp bài theo
  [`SUBMISSION.md`](SUBMISSION.md).
- **Sản phẩm:** `docs/EVALUATION.md` hoàn chỉnh, link video trong `report/README.md`, link repo
  trên LMS.
- **Cần hiểu:** lỗi đến từ STT, retrieval, prompt hay TTS.
- **Tự kiểm tra:** `voice-agent submission-check` báo "Sẵn sàng nộp bài" và CI xanh.

# Đánh giá voice agent local

Người thực hiện là NguyenSonTung, MSSV 2A202603658. Domain là hỏi đáp về kiến trúc và vận hành voice agent trong repo này. Tài liệu này tách rõ kiểm thử retrieval và model local khỏi phần đánh giá bằng micro chưa có bằng chứng.

## 1. Retrieval offline

Lệnh `./.venv/Scripts/voice-agent.exe eval` chạy với `.env` local và `eval/questions.json` cho kết quả:

```text
Retrieval accuracy: 100% (22/22)
```

Trong 22 câu có 18 câu thuộc phạm vi tài liệu và 4 câu ngoài phạm vi. Kết quả này chỉ đánh giá việc chọn mục trong knowledge base từ văn bản câu hỏi. Nó không đo STT, LLM, TTS hoặc hội thoại giọng nói.

## 2. Kiểm thử model local bằng văn bản

Lệnh `eval/local_benchmark.py` gửi cùng 5 câu cho Gemma 4 E4B qua llama.cpp, thực thi `search_knowledge` khi model gọi tool, rồi dùng Piper tạo âm thanh cho câu trả lời. File số liệu từng lượt là `eval/local_benchmark_results.json`. Server chạy với `--reasoning off`.

| Giới hạn token | Số câu được tool tra cứu | Số câu có nội dung trả lời | LLM trung bình | Piper trung bình |
| ---: | ---: | ---: | ---: | ---: |
| 120 | 5/5 | 5/5 | 1.474 s | 0.487 s |
| 180 | 5/5 | 5/5 | 1.470 s | 0.565 s |
| 300 | 5/5 | 5/5 | 1.468 s | 0.565 s |

Năm câu gồm VAD, STT, giảm độ trễ, API key khi chạy local và giá vàng. Câu giá vàng được Gemma từ chối theo kết quả tool. Trong lần thử ban đầu với reasoning bật, một số câu rỗng do hết giới hạn token; đã đổi launcher sang `--reasoning off`. Một câu hỏi ngắn về độ trễ từng bị model hỏi lại mà không gọi tool; đã bổ sung chỉ dẫn trong system prompt và chạy lại benchmark.

## 3. Đánh giá bằng giọng nói thật

Chưa có phiên micro/WebRTC và transcript cho toàn bộ 22 câu. Vì vậy chưa thể điền bảng STT nghe được, câu trả lời thực tế, tỷ lệ đúng bằng giọng nói, số lỗi STT, số lần ngắt lời hoặc độ trễ từ lúc ngừng nói đến lúc nghe tiếng bot. Không dùng benchmark văn bản thay cho các số này.

Kiểm tra phụ bằng giọng Piper tổng hợp rồi đưa qua Zipformer ở 16 kHz cho ba câu cho kết quả dưới đây. Đây là âm thanh nhân tạo, không thay thế phần đánh giá bằng micro.

| Câu tạo bằng Piper | Zipformer nhận dạng |
| --- | --- |
| VAD dùng để làm gì? | VỚI AI DÙNG ĐỂ LÀM GÌ |
| STT là gì? | TIẾT LÊ LÀ GÌ |
| Giá vàng hôm nay bao nhiêu? | GIÁ VÀNG HÔM NAY BAO NHIÊU |

Hai chữ viết tắt VAD và STT bị nhận dạng sai trong phép thử này. Cần kiểm tra các cách hỏi tự nhiên bằng giọng người và cân nhắc cách diễn đạt không dùng chữ viết tắt.

Khi có phiên thật, dùng `logs/transcript-*.jsonl` để đối chiếu từng câu trong `eval/questions.json`. Cần kiểm tra câu trả lời đúng, câu ngoài phạm vi bị từ chối và một lần ngắt lời. Không đưa thông tin cá nhân hoặc file ghi âm vào repo.

## 4. Phân tích lỗi và giới hạn

1. Gemma có thể dùng hết giới hạn token cho reasoning và trả về nội dung rỗng. Launcher hiện dùng `--reasoning off`; phép đo lại cho 15/15 câu có nội dung.
2. Câu hỏi ngắn “Làm sao để giảm độ trễ?” từng khiến Gemma hỏi ngược mà không tra tài liệu. Prompt hiện nêu rõ câu hỏi ngắn được hiểu trong domain voice agent; phép đo lại cho 15/15 lượt gọi tool. Đây chưa phải bảo đảm cho mọi cách hỏi.
3. Retrieval đạt 22/22 trên bộ câu viết tay, nhưng cách tìm từ khóa có thể bỏ sót câu đồng nghĩa xa hoặc chọn sai khi STT nghe sai. Phép thử âm thanh tổng hợp đã cho thấy rủi ro ở chữ viết tắt. Cần đánh giá với giọng nói thật trước khi kết luận chất lượng end-to-end.

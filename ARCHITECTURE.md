# Kiến trúc voice agent chạy local

Người thực hiện là NguyenSonTung, MSSV 2A202603658, lớp L3A. Domain là hỏi đáp về cách hoạt động và vận hành voice agent trong repo này. Người dùng mục tiêu là người học muốn hiểu VAD, STT, LLM, TTS, cấu hình local và cách tra cứu tài liệu. Agent chỉ trả lời các nội dung có trong `knowledge/faq.md`.

## 1. System overview

```text
Micro trình duyệt → WebRTC → Silero VAD → Sherpa-ONNX Zipformer STT
                                                ↓
                                        Gemma 4 E4B qua llama.cpp
                                                ↕
                                   search_knowledge → knowledge/faq.md
                                                ↓
Loa trình duyệt ← WebRTC ← Sherpa-ONNX Piper TTS
```

Pipecat điều phối pipeline, lượt nói, ngắt lời và lịch sử hội thoại. Transcript dạng JSONL được ghi tại `logs/transcript-*.jsonl`. WebRTC chạy trên `localhost:7860/client`, còn `llama-server` chạy trên `127.0.0.1:8080`. Model VAD, STT và TTS xử lý trên CPU. Gemma dùng bản llama.cpp HIP cho AMD Radeon RX 6900 XT.

## 2. Thành phần và cấu hình chốt

| Thành phần | Model hoặc nguồn | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| VAD | Silero đi kèm Pipecat | `VAD_STOP_SECS=0.2`, `VAD_CONFIDENCE=0.7` | Chạy local và có sẵn trong pipeline |
| STT | Sherpa-ONNX Zipformer tiếng Việt 30M | `STT_PROVIDER=sherpa_onnx`; 16 kHz, CPU | Model tiếng Việt đã có trong `src/Assets` |
| LLM | Gemma 4 E4B Q8_0 qua llama.cpp | `LLM_PROVIDER=llama_cpp`, `LLM_MAX_TOKENS=300`, `--reasoning off` | Dùng GGUF đã có trên máy; tắt reasoning để tránh câu trả lời rỗng do giới hạn token |
| TTS | Sherpa-ONNX Piper `vi_VN-vais1000-medium` | `TTS_PROVIDER=sherpa_onnx`, `TTS_SPEED=1.0`, 22.05 kHz | Model tiếng Việt chạy local |
| Knowledge base | `knowledge/faq.md`, 19 mục do bài làm biên soạn | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | Tra cứu từ khóa tiếng Việt bỏ dấu, dễ kiểm tra |

Các model local không cần API key. Script `run-local-llm.ps1` dùng đường dẫn model tại ổ F của máy này. Source vẫn giữ provider cloud để có thể chuyển cấu hình khi cần.

## 3. Grounding và dữ liệu

System prompt yêu cầu gọi `search_knowledge` cho mọi câu hỏi kiến thức, chỉ dùng kết quả tool, và từ chối khi `found=false`. Câu chào và lời cảm ơn được trả lời tự nhiên. Nếu STT nghe không rõ hoặc câu hỏi mơ hồ, agent hỏi lại. `KB_MIN_SCORE` ngăn mục có điểm quá thấp đi vào câu trả lời.

Giới hạn hiện tại là Gemma có thể bỏ qua lời yêu cầu gọi tool ở một số cách hỏi. Bài làm ghi lại trường hợp này trong kết quả tuning; kết quả retrieval 100% tự nó không chứng minh toàn bộ hội thoại đã được grounding. Không commit `.env`, file ghi âm, video hoặc transcript chứa thông tin cá nhân.

## 4. Thí nghiệm tuning

Benchmark chạy bằng `eval/local_benchmark.py` trên cùng 5 câu text cho ba mức `LLM_MAX_TOKENS` 120, 180 và 300. Script đo thời gian từ yêu cầu LLM đầu tiên đến hết câu trả lời, rồi đo thời gian Piper tạo âm thanh cho câu trả lời. Đây là số đo xử lý model local. Nó không bao gồm micro, WebRTC, chờ VAD, STT hoặc thời điểm người nghe bắt đầu nghe tiếng. File số liệu gốc là `eval/local_benchmark_results.json`.

| `LLM_MAX_TOKENS` | LLM trung bình (s) | TTS trung bình (s) | Tool được gọi | Trả lời có nội dung | Ghi chú |
| ---: | ---: | ---: | ---: | ---: | --- |
| 120 | 1.474 | 0.487 | 5/5 | 5/5 | Nhanh nhất trong phép đo này |
| 180 | 1.470 | 0.565 | 5/5 | 5/5 | Khác biệt nhỏ so với 120 |
| 300 | 1.468 | 0.565 | 5/5 | 5/5 | Giữ giới hạn mặc định để có dư địa cho câu dài hơn |

Mỗi hàng có 5 câu, trong đó một câu ngoài phạm vi. Tất cả 15 lượt gọi tool và 15 lượt trả lời có nội dung sau khi tắt reasoning và bổ sung quy tắc prompt cho câu hỏi ngắn. Chênh lệch trung bình giữa ba cấu hình rất nhỏ trên bộ câu này nên giữ `LLM_MAX_TOKENS=300` làm cấu hình chốt; số token thực tế cần cho câu trả lời không chạm giới hạn thấp hơn trong phép đo. Lần chạy ban đầu khi reasoning còn bật tạo một số câu rỗng; đó là lý do sửa script launcher. Số lần bị cắt lời và độ trễ từ lúc ngừng nói đến tiếng đầu tiên cần đo trong phiên dùng micro thật. Không suy ra các số đó từ benchmark text.

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Bằng chứng hiện có |
| --- | --- | --- |
| Câu ngoài tài liệu | Tool trả `found=false`; bot từ chối lịch sự | Retrieval offline và yêu cầu local Gemma cho câu giá vàng đã kiểm tra |
| STT nghe sai hoặc câu mơ hồ | Hỏi lại ngắn | Prompt có quy tắc; chưa kiểm tra bằng micro |
| Người dùng ngắt lời | Pipecat dừng bot và nhận câu mới khi `ALLOW_INTERRUPTIONS=true` | Cấu hình có; chưa quay demo ngắt lời |
| Model local không chạy | Báo lỗi kết nối hoặc đường dẫn model; không tự gọi provider cloud | Kiểm tra đường dẫn bằng `voice-agent check`; launcher có kiểm tra GGUF và exe |
| Người dùng im lặng lâu | Chờ câu mới | Chưa kiểm tra trong phiên WebRTC thật |

## 6. Tái lập

Máy thử nghiệm dùng Windows, Python 3.13.5, `pipecat-ai` 1.18.0, `sherpa-onnx` 1.13.8 và AMD Radeon RX 6900 XT. Chạy `./run-local-llm.ps1`, sau đó `./.venv/Scripts/voice-agent.exe run` trong PowerShell. Chạy `./.venv/Scripts/voice-agent.exe eval` để đo retrieval và `eval/local_benchmark.py` để đo các thành phần LLM/TTS. Số liệu tuning cần ghi lại cùng cấu hình `--reasoning off`; lần chạy đầu với reasoning bật từng có câu trả lời rỗng do giới hạn token.

# Vì sao chọn Pipecat

Tiêu chí của bài làm này là chạy trên máy với model tiếng Việt, không cần API key sau khi cài đặt,
chỉnh tham số qua `.env` và giữ được pipeline voice agent rõ ràng để đánh giá từng thành phần.

| Lựa chọn | Chạy local nhanh | Số key tối thiểu | Tiếng Việt | Đổi provider | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| **Pipecat** (chọn) | Có: `voice-agent run` mở UI WebRTC tại `localhost:7860/client` | 0 với Silero, Sherpa-ONNX và llama.cpp | Có với Zipformer và Piper tiếng Việt | Đổi qua `.env` | Pipeline tách được VAD, STT, LLM, TTS và tool |
| LiveKit Agents | Cần LiveKit server/Cloud + token | 1 + tài khoản LiveKit | Có | Nhiều plugin | Mạnh cho production, setup lâu hơn |
| FastRTC (Gradio) | Rất nhanh, STT/TTS local | 1 (chỉ LLM) | STT/TTS local mặc định chủ yếu tiếng Anh | Tự viết | Phiên bản 0.0.x, ít cập nhật |
| OpenAI Realtime (speech-to-speech) | Nhanh | 1 | Có | Khoá vào một nhà cung cấp | Không thấy rõ từng bước STT/LLM/TTS — khó học và khó debug |

## Kiến thức Pipecat cần nắm

- **Frame**: đơn vị dữ liệu chạy trong pipeline (audio, text, lệnh ngắt…).
- **Processor / Service**: STT, LLM, TTS đều là processor nhận frame và phát frame.
- **Pipeline**: danh sách processor theo thứ tự, xem `src/voice_agent/bot.py`.
- **Transport**: đưa âm thanh vào/ra. Starter dùng SmallWebRTC (P2P, không cần server
  trung gian). Muốn gọi điện thoại hoặc phòng họp thì đổi transport, giữ nguyên phần còn lại.
- **Context aggregator**: gom câu người dùng/bot vào lịch sử hội thoại cho LLM.
- **Function calling**: `llm.register_function(...)` + `ToolsSchema` trong `LLMContext`.

Tài liệu: <https://docs.pipecat.ai> · Mã nguồn: <https://github.com/pipecat-ai/pipecat>

## Vì sao không dùng thẳng `pipecat init`

`pipecat init` sinh một `bot.py` chạy được nhưng cấu hình nằm rải trong code. Starter này giữ
nguyên cấu trúc pipeline của template chính thức, và tách thêm:

- `config.py`: mọi tham số qua `.env`, có validate → lỗi cấu hình báo ngay khi khởi động;
- `knowledge.py` + `tools.py`: grounding bằng tool, test được offline;
- test + CI: bảo đảm repo của học viên luôn ở trạng thái chạy được.

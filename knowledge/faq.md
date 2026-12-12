# Hỏi đáp về voice agent chạy local

Mỗi mục bắt đầu bằng "## Câu hỏi". Phần bên dưới là câu trả lời mà agent được phép dùng.
Phạm vi tài liệu là cách hoạt động và vận hành voice agent trong repo này.

## Voice agent là gì?
Voice agent là hệ thống trò chuyện bằng giọng nói: nghe người dùng nói, hiểu ý định, có thể gọi công cụ để lấy thông tin, rồi trả lời lại bằng giọng nói theo thời gian thực.

## Pipeline cascade STT LLM TTS hoạt động như thế nào?
Pipeline cascade gồm ba bước nối tiếp. Speech-to-Text chuyển giọng nói thành văn bản, mô hình ngôn ngữ LLM đọc văn bản và tạo câu trả lời, sau đó Text-to-Speech đọc câu trả lời thành giọng nói. Ưu điểm là dễ thay từng thành phần và dễ debug.

## Speech-to-Text STT là gì?
Speech-to-Text, hay nhận dạng giọng nói, là mô hình chuyển âm thanh thành văn bản. Ví dụ Whisper, GPT-4o Transcribe hoặc Deepgram Nova. Chất lượng STT ảnh hưởng trực tiếp tới việc agent hiểu đúng câu hỏi.

## Text-to-Speech TTS là gì?
Text-to-Speech là mô hình tổng hợp giọng nói từ văn bản. Dự án dùng Sherpa-ONNX Piper tiếng Việt để tạo âm thanh trên máy. Có thể chỉnh tốc độ bằng TTS_SPEED.

## VAD phát hiện giọng nói là gì?
VAD, viết tắt của Voice Activity Detection, xác định lúc nào người dùng đang nói và lúc nào im lặng. Dự án này dùng Silero VAD. Tham số stop secs quyết định im lặng bao lâu thì coi là người dùng đã nói xong.

## Độ trễ latency trong voice agent là gì?
Độ trễ là khoảng thời gian từ lúc người dùng ngừng nói đến lúc nghe được âm thanh đầu tiên của bot. Độ trễ gồm thời gian chờ VAD, STT, thời gian ra token đầu tiên của LLM và thời gian tạo âm thanh của TTS.

## Làm sao để giảm độ trễ?
Có thể giảm stop secs của VAD, chọn model LLM nhỏ và nhanh, giới hạn số token trả lời và dùng thiết bị tính toán phù hợp. Stop secs quá nhỏ dễ cắt ngang khi người dùng ngập ngừng.

## Barge-in hay ngắt lời là gì?
Barge-in là khả năng người dùng nói chen ngang khi bot đang nói. Khi phát hiện người dùng nói, bot dừng phát âm thanh và lắng nghe câu mới. Trong dự án này bật tắt bằng biến ALLOW INTERRUPTIONS.

## Function calling giúp gì cho voice agent?
Function calling cho phép LLM gọi công cụ như tra cứu tài liệu, kiểm tra đơn hàng hay đặt lịch. Nhờ vậy câu trả lời dựa trên dữ liệu thật thay vì mô hình tự đoán, giảm hiện tượng bịa thông tin.

## Pipecat là gì?
Pipecat là framework mã nguồn mở bằng Python để xây dựng voice agent thời gian thực. Pipecat ghép các thành phần như transport, STT, LLM, TTS thành một pipeline và hỗ trợ nhiều nhà cung cấp dịch vụ khác nhau.

## Dự án dùng mô hình nhận dạng tiếng Việt nào?
Dự án dùng Sherpa-ONNX Zipformer tiếng Việt trong thư mục src/Assets/sherpa-onnx-zipformer-vi-30M-2026-02-09. Model nhận âm thanh và trả về văn bản tiếng Việt trên máy.

## Mô hình ngôn ngữ local được chạy bằng gì?
Dự án dùng Gemma 4 E4B dạng GGUF với chương trình llama.cpp. Script run-local-llm.ps1 khởi động llama-server trên máy ở cổng 8080. Agent kết nối qua endpoint tương thích OpenAI tại localhost.

## Agent có cần API key khi chạy hoàn toàn local không?
Không. Khi LLM_PROVIDER là llama_cpp và STT_PROVIDER cùng TTS_PROVIDER là sherpa_onnx, agent dùng các model trên máy và không cần API key. Cần cài thư viện và tải model trước khi chạy offline.

## Cách khởi động voice agent local như thế nào?
Muốn bật bot trên máy, chạy run-local-llm.ps1 trước và chờ llama-server sẵn sàng. Sau đó chạy voice-agent run và mở localhost:7860/client trong trình duyệt. Cho phép truy cập micro rồi bấm Connect.

## Model VAD Silero nằm ở đâu và chạy thế nào?
Silero VAD được Pipecat nạp từ model đóng gói cùng thư viện và chạy trên CPU. Tham số VAD_STOP_SECS xác định thời gian im lặng để kết thúc lượt nói; VAD_CONFIDENCE là ngưỡng nhận diện giọng nói.

## Cách thay đổi tốc độ giọng đọc Piper?
Đổi TTS_SPEED trong .env rồi khởi động lại voice agent. Giá trị 1.0 là tốc độ bình thường; giá trị thấp hơn đọc chậm hơn và giá trị cao hơn đọc nhanh hơn.

## Knowledge base được tra cứu như thế nào?
Tài liệu FAQ được tìm kiếm bằng tool search_knowledge. Tool đọc knowledge/faq.md và tìm mục bằng từ khóa tiếng Việt đã chuẩn hóa bỏ dấu. KB_TOP_K giới hạn số mục trả về và KB_MIN_SCORE đặt ngưỡng chấp nhận kết quả.

## Khi câu hỏi ngoài phạm vi tài liệu agent xử lý thế nào?
Khi search_knowledge không tìm thấy mục phù hợp, tool trả found=false. System prompt yêu cầu agent nói rằng chưa có thông tin trong tài liệu và gợi ý hỏi chủ đề khác.

## Transcript được ghi ở đâu?
Mỗi phiên hội thoại ghi transcript dạng JSONL trong thư mục logs với tên transcript theo mã phiên. Không đưa file ghi âm hay thông tin cá nhân vào repo.

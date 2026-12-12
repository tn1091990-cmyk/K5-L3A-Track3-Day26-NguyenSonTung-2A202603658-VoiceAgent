# Day 26 — Multimodal 2: Voice Agent hỏi đáp

Track 3A / 3B · Voice model & agent

Bài làm cá nhân của NguyenSonTung (MSSV 2A202603658, lớp L3A). Domain là hỏi đáp về cách hoạt động và vận hành voice agent chạy local trong repo này. Tài liệu nằm ở `knowledge/faq.md`, gồm 19 mục.

| | |
| --- | --- |
| Hình thức | **Cá nhân** hoặc **nhóm 2–3 người** |
| Thời lượng | 4 giờ |
| Deadline | **23h59 ngày làm lab (GMT+7)**, coach có thể gia hạn tối đa 48 giờ |
| Nộp bài | **Mỗi cá nhân** tự nộp link repo lên LMS, kể cả khi làm nhóm |

Tài liệu: [Checkpoints](CHECKPOINTS.md) · [Hướng dẫn nộp](SUBMISSION.md) ·
[Tiêu chí chấm](RUBRIC.md) · [Quy định](RULES.md) · [Thông tin nhóm](TEAM.md)

## Mục tiêu

Xây dựng một **voice agent hỏi đáp bằng tiếng Việt** chạy thời gian thực trên trình duyệt:

- nghe người dùng nói (STT), hiểu câu hỏi, trả lời bằng giọng nói (TTS);
- chỉ trả lời dựa trên **knowledge base** của bạn qua tool `search_knowledge` — không bịa;
- từ chối lịch sự khi câu hỏi nằm ngoài tài liệu;
- tinh chỉnh được giọng, model, độ trễ, ngắt lời bằng file `.env`, không cần sửa code.

Framework: [Pipecat](https://github.com/pipecat-ai/pipecat) (mã nguồn mở, Python). Lý do chọn và
so sánh với các lựa chọn khác: [`docs/01-framework-choice.md`](docs/01-framework-choice.md).

### Bức tranh tổng thể

```mermaid
flowchart LR
    MIC(["🎙️ Người dùng nói"]) --> VAD["⏱️ Silero VAD<br/>chạy trên máy"]
    VAD --> STT["📝 Sherpa-ONNX Zipformer<br/>tiếng Việt"]
    STT --> LLM["🧠 llama.cpp + Gemma 4 E4B<br/>chạy trên máy"]
    LLM --> TTS["🗣️ Sherpa-ONNX Piper<br/>tiếng Việt"]
    TTS --> SPK(["🔊 Người dùng nghe"])
    LLM <-->|"tool<br/>search_knowledge"| KB[("📚 knowledge/faq.md")]
    LLM -.->|"ghi lượt"| LOG[("logs/transcript-*.jsonl")]

    classDef io fill:#e3f2fd,stroke:#1e88e5,color:#0d47a1
    classDef ai fill:#ede7f6,stroke:#5e35b1,color:#311b92
    classDef data fill:#fff8e1,stroke:#f9a825,color:#5d4037
    class MIC,SPK io
    class VAD,STT,LLM,TTS ai
    class KB,LOG data
```

Âm thanh đi qua trình duyệt (WebRTC, `localhost:7860/client`) vào pipeline Pipecat. Silero VAD,
Sherpa-ONNX STT, Sherpa-ONNX TTS và llama.cpp chạy trên máy. Sau khi cài thư viện và tải model,
luồng này không cần API key hay kết nối Internet. Cấu hình nằm trong `.env`; kiến thức nằm trong
`knowledge/faq.md`.

### Một lượt hỏi đáp diễn ra thế nào

```mermaid
sequenceDiagram
    autonumber
    actor U as 🧑 Người dùng
    participant V as VAD
    participant S as STT
    participant L as LLM
    participant K as 📚 Knowledge base
    participant T as TTS

    U->>V: "Thư viện mở cửa mấy giờ?"
    Note over V: chờ im lặng VAD_STOP_SECS (0.2s)
    V->>S: đoạn âm thanh
    S->>L: "thư viện mở cửa mấy giờ"
    L->>K: search_knowledge("giờ mở cửa thư viện")
    K-->>L: found=true · "8h–21h các ngày trong tuần"
    L->>T: "Thư viện mở từ 8 giờ sáng đến 9 giờ tối."
    T-->>U: 🔊 phát giọng nói
    Note over U,T: Câu ngoài tài liệu → found=false → "Xin lỗi, mình chưa có thông tin này."
```

> Ví dụ đã điền đầy đủ (domain *Thư viện trường*) để tham khảo khi làm bài:
> [`docs/examples/`](docs/examples/README.md)

## 1. Cài đặt luồng local

Yêu cầu Windows, Python 3.11–3.14 và trình duyệt Chrome hoặc Edge có micro. Repo hiện dùng bản
`llama-server.exe` cho AMD Radeon tại `F:\AIModel\llama-bin-win-hip-radeon-x64` và model Gemma GGUF
tại `F:\AIModel\Gemma4-E4B`. Nếu đặt ở nơi khác, sửa hai đường dẫn trong `run-local-llm.ps1`.

Tại thư mục gốc của repo, cài đặt thư viện bằng PowerShell:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e '.[local,dev]'
```

Nếu chưa có `.env`, sao chép `.env.example` thành `.env`. Đặt các giá trị sau trong `.env`:

```dotenv
LLM_PROVIDER=llama_cpp
LLM_MODEL=gemma-4-E4B-it-Q8_0.gguf
LLM_BASE_URL=http://127.0.0.1:8080/v1
STT_PROVIDER=sherpa_onnx
STT_MODEL=src/Assets/sherpa-onnx-zipformer-vi-30M-2026-02-09
TTS_PROVIDER=sherpa_onnx
TTS_MODEL=src/Assets/vits-piper-vi_VN-vais1000-medium
TTS_SPEED=1.0
```

Các file Zipformer nằm trong `src/Assets/sherpa-onnx-zipformer-vi-30M-2026-02-09`. Model Piper
cần có `vi_VN-vais1000-medium.onnx`, `tokens.txt` và thư mục `espeak-ng-data` trong
`src/Assets/vits-piper-vi_VN-vais1000-medium`. Nếu chưa có model Piper, tải gói
[`vits-piper-vi_VN-vais1000-medium.tar.bz2`](https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-vi_VN-vais1000-medium.tar.bz2)
và giải nén vào `src/Assets`. File GGUF và model giọng nói không cần commit lên Git.

Silero VAD chạy trên CPU bằng model đi kèm gói Pipecat. Các tham số `VAD_STOP_SECS` và
`VAD_CONFIDENCE` nằm trong `.env`; không cần khởi động một dịch vụ VAD riêng.

Kiểm tra đường dẫn và cấu hình:

```powershell
.\.venv\Scripts\voice-agent.exe check
```

## 2. Chạy luồng local

Mở hai cửa sổ PowerShell tại thư mục gốc của repo. Ở cửa sổ thứ nhất, khởi động Gemma:

```powershell
.\run-local-llm.ps1
```

Đợi `llama-server` báo sẵn sàng trên cổng 8080. Ở cửa sổ thứ hai, khởi động voice agent:

```powershell
.\.venv\Scripts\voice-agent.exe run
```

Mở <http://localhost:7860/client>, bấm **Connect**, cho phép micro và nói thử:
*"Voice agent là gì?"*, *"Làm sao để giảm độ trễ?"*, *"Giá vàng hôm nay bao nhiêu?"*.

Transcript mỗi phiên được ghi tại `logs/transcript-<session>.jsonl`. Log terminal in
`TTFB` của STT/LLM/TTS — dùng để điền bảng latency.

Lệnh hữu ích khác (không cần mic và không gọi LLM):

```bash
voice-agent ask "độ trễ là gì"     # xem tool search_knowledge trả gì
voice-agent eval                   # retrieval accuracy trên eval/questions.json
```

## 3. Tuỳ chỉnh bằng `.env`

| Nhóm | Biến | Ý nghĩa |
| --- | --- | --- |
| Agent | `AGENT_NAME`, `AGENT_PERSONA`, `AGENT_GREETING`, `AGENT_LANGUAGE` | Tên, tính cách, câu chào, ngôn ngữ |
| Kiến thức | `KNOWLEDGE_PATH`, `KB_TOP_K`, `KB_MIN_SCORE` | File tài liệu, số kết quả, ngưỡng "tìm thấy" |
| LLM | `LLM_PROVIDER` (`llama_cpp`/`openai`/`anthropic`), `LLM_MODEL`, `LLM_BASE_URL`, `LLM_TEMPERATURE`, `LLM_MAX_TOKENS` | `llama_cpp` gọi `llama-server` trên máy qua endpoint tương thích OpenAI |
| STT | `STT_PROVIDER` (`sherpa_onnx`/`openai`/`deepgram`), `STT_MODEL` | Với `sherpa_onnx`, `STT_MODEL` là thư mục chứa encoder, decoder, joiner và tokens |
| TTS | `TTS_PROVIDER` (`sherpa_onnx`/`openai`/`cartesia`), `TTS_MODEL`, `TTS_VOICE`, `TTS_SPEED`, `TTS_INSTRUCTIONS` | Với `sherpa_onnx`, `TTS_MODEL` là thư mục Piper; `TTS_VOICE` và `TTS_INSTRUCTIONS` chỉ áp dụng cho provider tương ứng |
| Turn-taking | `VAD_STOP_SECS`, `VAD_CONFIDENCE`, `ALLOW_INTERRUPTIONS` | Khi nào coi là nói xong, có cho ngắt lời không |

Cách chỉnh từng tham số và trade-off: [`docs/02-tuning.md`](docs/02-tuning.md).
Mọi giá trị được kiểm tra khi khởi động; sai sẽ báo lỗi rõ ràng thay vì chạy lỗi giữa chừng.
Các đường dẫn model tương đối được tính từ thư mục gốc của repo. Có thể chọn lại provider cloud
qua `.env`; khi đó cần API key tương ứng. `voice-agent check --online` chỉ kiểm tra các provider
cloud, không kiểm tra việc `llama-server` đã sẵn sàng.

## 4. Cấu trúc repo

```text
src/voice_agent/
├── config.py      # đọc + validate .env (không import Pipecat)
├── knowledge.py   # parse knowledge/faq.md, tìm kiếm từ khoá có IDF, bỏ dấu tiếng Việt
├── tools.py       # tool search_knowledge cho function calling
├── prompts.py     # system prompt cho voice (ngắn, không markdown, bắt buộc grounding)
├── services.py    # factory STT / LLM / TTS / VAD theo provider
├── local_speech.py # adapter Sherpa-ONNX Zipformer và Piper cho Pipecat
├── bot.py         # pipeline Pipecat + transcript
├── evaluation.py  # đánh giá retrieval offline
└── cli.py         # voice-agent check | ask | eval | run | submission-check
knowledge/faq.md   # tài liệu — bạn thay bằng domain của mình
eval/questions.json
ARCHITECTURE.md    # bạn hoàn thiện
docs/EVALUATION.md # bạn hoàn thiện
report/README.md   # bạn điền: link video demo, khai báo dùng AI
TEAM.md            # bạn điền nếu làm nhóm
CHECKPOINTS.md     # lộ trình CP1–CP5
SUBMISSION.md      # cách đặt tên và nộp bài
RUBRIC.md          # tiêu chí chấm
RULES.md           # quy định
run-local-llm.ps1   # khởi động llama-server với Gemma 4 E4B
LOCAL.md           # ghi chú cấu hình local
```

## 5. Bài tập

Làm cá nhân hoặc nhóm 2–3 người. Fork repo rồi **đổi tên** theo mẫu:

- Cá nhân: `K5-<L3A/L3B>-Track3-Day26-HoTen-MSSV-VoiceAgent`
- Nhóm: `K5-<L3A/L3B>-Track3-Day26-TenNhom-VoiceAgent`

Chi tiết từng checkpoint (thời gian, sản phẩm, cách tự kiểm tra): [`CHECKPOINTS.md`](CHECKPOINTS.md).

```mermaid
flowchart LR
    A["① Chạy baseline<br/><i>voice-agent run</i>"] --> B["② Chọn domain<br/><i>knowledge/faq.md ≥ 15 mục</i>"]
    B --> C["③ Bộ đánh giá<br/><i>eval ≥ 15 câu · ≥ 80%</i>"]
    C --> D["④ Tuning<br/><i>≥ 3 cấu hình, đo latency</i>"]
    D --> E["⑤ Đánh giá bằng giọng<br/><i>docs/EVALUATION.md</i>"]
    E --> F{"voice-agent<br/>submission-check"}
    F -->|"✓ tất cả đạt"| G(["📦 Nộp: repo + video demo"])
    F -->|"✗ còn mục chưa đạt"| B
    E -.->|"cộng điểm"| H["⑥ Nâng cao<br/><i>docs/advanced/</i>"]

    classDef step fill:#e8f5e9,stroke:#43a047,color:#1b5e20
    classDef gate fill:#fff3e0,stroke:#fb8c00,color:#e65100
    classDef done fill:#e3f2fd,stroke:#1e88e5,color:#0d47a1
    class A,B,C,D,E step
    class F gate
    class G,H done
```

1. **CP1 — Chạy baseline.** Cài đặt, chạy, hỏi 5 câu. Ghi lại vấn đề quan sát được.
2. **CP2 — Chọn domain.** Thay `knowledge/faq.md` bằng tài liệu thật của một domain (quy chế học vụ,
   FAQ sản phẩm, hướng dẫn thủ tục…), **tối thiểu 15 mục**. Đổi `AGENT_NAME`,
   `AGENT_PERSONA`, `AGENT_GREETING` cho phù hợp.
3. **CP3 — Bộ đánh giá.** Viết lại `eval/questions.json`: tối thiểu 15 câu, trong đó ít nhất 3 câu ngoài
   phạm vi (`"expect": null`). Diễn đạt khác với heading (đồng nghĩa, không dấu, văn nói).
   `voice-agent eval` phải đạt ≥ 80%.
4. **CP4 — Tuning.** Thử ít nhất 3 cấu hình (VAD, model, voice, max tokens…). Đo latency và chất lượng,
   ghi vào `ARCHITECTURE.md` mục 4.
5. **CP5 — Đánh giá end-to-end và nộp bài.** Hỏi bằng giọng nói đủ bộ câu hỏi, điền
   `docs/EVALUATION.md` từ transcript trong `logs/`, quay video demo.
6. **Nâng cao (chọn ≥ 1, cộng điểm).** Xem [`docs/advanced/`](docs/advanced/).

`pytest` và CI sẽ fail nếu knowledge base sai định dạng, eval không khớp KB, hoặc có key
trong repo. Đây là điều kiện tối thiểu, không phải toàn bộ điểm.

## 6. Nộp bài

```bash
ruff check . && pytest -q
voice-agent submission-check
```

`submission-check` kiểm tra: `ARCHITECTURE.md` và `docs/EVALUATION.md` không còn `TODO`,
KB ≥ 15 mục, eval ≥ 15 câu (≥ 3 ngoài phạm vi), retrieval ≥ 80%, `report/README.md` có link
video Google Drive, `.env` không bị commit.

Cần nộp:

1. Video demo 1–2 phút (màn hình + tiếng) gồm một câu trả lời đúng, một câu ngoài phạm vi bị từ
   chối và một lần ngắt lời bot. Tải lên Google Drive, dán link vào `report/README.md`.
2. **Mỗi cá nhân** tự nộp link repo (CI xanh) lên LMS trước **23h59 ngày làm lab (GMT+7)**.

**Không** commit `.env`, API key, file ghi âm. Transcript chỉ đưa trích đoạn vào `EVALUATION.md`.

Hướng dẫn đầy đủ và checklist: [`SUBMISSION.md`](SUBMISSION.md).

## Tiêu chí chấm

100 điểm bắt buộc và tối đa 10 điểm bonus, tổng điểm không quá 100. Bảng điểm, bằng chứng cần có
và các lỗi bị trừ điểm: [`RUBRIC.md`](RUBRIC.md).

## Xử lý sự cố

| Triệu chứng | Cách xử lý |
| --- | --- |
| `voice-agent check` báo thiếu model local | Kiểm tra `STT_MODEL` và `TTS_MODEL`, giải nén đầy đủ file model vào `src/Assets` |
| Agent không kết nối được LLM | Khởi động `run-local-llm.ps1`, chờ server sẵn sàng và kiểm tra `LLM_BASE_URL` |
| Trang mở được nhưng không nghe thấy gì | Cho phép micro; dùng `localhost` (không dùng IP) vì WebRTC cần secure context |
| Bot cắt lời khi bạn ngập ngừng | Tăng `VAD_STOP_SECS` dần từ mặc định 0.2 (thử 0.6–1.0) |
| Bot tự ngắt vì nghe tiếng loa của chính nó | Dùng tai nghe, hoặc `ALLOW_INTERRUPTIONS=false` |
| Bot nói "chưa có thông tin" với câu có trong tài liệu | `voice-agent ask "<câu>"` để xem điểm; hạ `KB_MIN_SCORE` hoặc thêm từ khoá vào heading |
| Lỗi 401 / 429 khi chọn provider cloud | Kiểm tra API key hoặc quota của provider đó |
| Cài `onnxruntime` lỗi | Dùng Python 3.11–3.13 |

# Local Gemma LLM

Start `run-local-llm.ps1` in PowerShell. It uses the Gemma GGUF and Radeon HIP llama.cpp build at the paths specified by the project owner. The launcher passes `--reasoning off` so Gemma can complete short voice answers within the configured token limit.

Install the local speech dependencies once with `./.venv/Scripts/python.exe -m pip install -e '.[local]'`. Set these values in `.env` to route the voice pipeline through the local models.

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

The Sherpa-ONNX STT adapter reads the bundled Vietnamese Zipformer. The Piper TTS model is downloaded from the official Sherpa-ONNX release into `src/Assets`. Both run on CPU. Cloud providers remain selectable through `.env`.

"""Sherpa-ONNX adapters for Pipecat's segmented STT and TTS interfaces."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import sherpa_onnx
from pipecat.frames.frames import TranscriptionFrame, TTSAudioRawFrame
from pipecat.services.stt_service import SegmentedSTTService
from pipecat.services.tts_service import TTSService


class SherpaZipformerSTTService(SegmentedSTTService):
    def __init__(self, model_dir: Path):
        super().__init__(sample_rate=16000)
        self.recognizer = sherpa_onnx.OfflineRecognizer.from_transducer(
            encoder=str(model_dir / "encoder.onnx"),
            decoder=str(model_dir / "decoder.onnx"),
            joiner=str(model_dir / "joiner.onnx"),
            tokens=str(model_dir / "tokens.txt"),
            num_threads=2,
            provider="cpu",
        )

    def _recognize(self, audio: bytes) -> str:
        stream = self.recognizer.create_stream()
        samples = np.frombuffer(audio, dtype=np.int16).astype(np.float32) / 32768.0
        if not samples.size or float(np.max(np.abs(samples))) < 0.001:
            return ""
        stream.accept_waveform(16000, samples)
        self.recognizer.decode_stream(stream)
        return stream.result.text.strip()

    async def run_stt(self, audio: bytes):
        result = await asyncio.to_thread(self._recognize, audio)
        if result:
            yield TranscriptionFrame(
                text=result, user_id="", timestamp=datetime.now(UTC).isoformat(),
                finalized=True,
            )


class SherpaPiperTTSService(TTSService):
    def __init__(self, model_dir: Path, speed: float = 1.0):
        super().__init__(sample_rate=22050)
        config = sherpa_onnx.OfflineTtsConfig(
            model=sherpa_onnx.OfflineTtsModelConfig(
                vits=sherpa_onnx.OfflineTtsVitsModelConfig(
                    model=str(model_dir / "vi_VN-vais1000-medium.onnx"),
                    tokens=str(model_dir / "tokens.txt"),
                    data_dir=str(model_dir / "espeak-ng-data"),
                ),
                num_threads=2,
            ),
        )
        if not config.validate():
            raise ValueError(f"Invalid Sherpa Piper model: {model_dir}")
        self.tts = sherpa_onnx.OfflineTts(config)
        self.speed = speed

    async def run_tts(self, text: str, context_id: str):
        generated = await asyncio.to_thread(self.tts.generate, text, 0, self.speed)
        pcm = (np.clip(generated.samples, -1, 1) * 32767).astype(np.int16).tobytes()
        if pcm:
            yield TTSAudioRawFrame(
                audio=pcm, sample_rate=generated.sample_rate, num_channels=1,
                context_id=context_id,
            )

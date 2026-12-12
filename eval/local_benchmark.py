"""Measure local model processing with five text questions and three settings.

This is a component benchmark. It does not measure WebRTC, live VAD or microphone timing.
"""

from __future__ import annotations

import json
import time
from dataclasses import replace

from openai import OpenAI

from voice_agent.config import PROJECT_ROOT, load_config
from voice_agent.knowledge import KnowledgeBase
from voice_agent.prompts import build_system_prompt
from voice_agent.services import build_tts
from voice_agent.tools import search_knowledge

QUESTIONS = [
    "VAD dùng để làm gì?",
    "STT là gì?",
    "Làm sao để giảm độ trễ?",
    "Agent có cần API key khi chạy local không?",
    "Giá vàng hôm nay bao nhiêu?",
]
TOOL = {
    "type": "function",
    "function": {
        "name": "search_knowledge",
        "description": "Tìm câu trả lời trong tài liệu. Bắt buộc dùng trước mọi câu hỏi kiến thức.",
        "parameters": {
            "type": "object",
            "properties": {"query": {"type": "string"}},
            "required": ["query"],
        },
    },
}


def measure():
    cfg = load_config()
    cfg.validate()
    client = OpenAI(base_url=cfg.llm_base_url, api_key="local")
    kb = KnowledgeBase.from_file(cfg.knowledge_path)
    tts = build_tts(cfg)
    records = []
    for max_tokens in (120, 180, 300):
        setting = replace(cfg, llm_max_tokens=max_tokens)
        for question in QUESTIONS:
            messages = [
                {"role": "system", "content": build_system_prompt(setting)},
                {"role": "user", "content": question},
            ]
            started = time.perf_counter()
            first = client.chat.completions.create(
                model=setting.llm_model, messages=messages, tools=[TOOL],
                temperature=setting.llm_temperature, max_tokens=max_tokens,
            )
            message = first.choices[0].message
            calls = message.tool_calls or []
            if calls:
                messages.append(message.model_dump(exclude_none=True))
                for call in calls:
                    arguments = json.loads(call.function.arguments)
                    result = search_knowledge(kb, setting, arguments.get("query", ""))
                    messages.append({"role": "tool", "tool_call_id": call.id,
                                     "content": json.dumps(result, ensure_ascii=False)})
                second = client.chat.completions.create(
                    model=setting.llm_model, messages=messages,
                    temperature=setting.llm_temperature, max_tokens=max_tokens,
                )
                answer = second.choices[0].message.content or ""
            else:
                answer = message.content or ""
            llm_seconds = time.perf_counter() - started
            synth_started = time.perf_counter()
            generated = tts.tts.generate(answer, 0, setting.tts_speed) if answer else None
            tts_seconds = time.perf_counter() - synth_started
            record = {
                "max_tokens": max_tokens, "question": question,
                "tool_called": bool(calls), "answer": answer,
                "llm_seconds": round(llm_seconds, 3),
                "tts_seconds": round(tts_seconds, 3),
                "audio_seconds": round(len(generated.samples) / generated.sample_rate, 3)
                if generated is not None else 0,
            }
            records.append(record)
            print(json.dumps(record, ensure_ascii=False), flush=True)
    out = PROJECT_ROOT / "eval" / "local_benchmark_results.json"
    out.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {out}")


if __name__ == "__main__":
    measure()

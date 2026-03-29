"""
Local LLM wrapper using HuggingFace Transformers pipeline.
Downloads model automatically on first run — no API key required.
Recommended models for corporate laptops (CPU-friendly):
  - TinyLlama/TinyLlama-1.1B-Chat-v1.0  (~600 MB, fast)
  - microsoft/phi-2                        (~2.8 GB, better quality)
  - TheBloke/Mistral-7B-Instruct-v0.1-GGUF (requires llama-cpp-python)
"""

import logging
from functools import lru_cache
from typing import Optional

from langchain_huggingface import HuggingFacePipeline
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
import torch

from config import LLM_MODEL_ID, LLM_MAX_NEW_TOKENS, LLM_TEMPERATURE, LLM_DEVICE

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def _load_pipeline():
    logger.info(f"Loading LLM: {LLM_MODEL_ID} on {LLM_DEVICE}")
    logger.info("This will download the model on first run (~600 MB for TinyLlama)...")

    tokenizer = AutoTokenizer.from_pretrained(LLM_MODEL_ID)
    model = AutoModelForCausalLM.from_pretrained(
        LLM_MODEL_ID,
        torch_dtype=torch.float32,
        device_map=LLM_DEVICE,
        low_cpu_mem_usage=True,
    )

    hf_pipeline = pipeline(
        "text-generation",
        model=model,
        tokenizer=tokenizer,
        max_new_tokens=LLM_MAX_NEW_TOKENS,
        temperature=LLM_TEMPERATURE,
        do_sample=LLM_TEMPERATURE > 0,
        repetition_penalty=1.1,
        return_full_text=False,
    )

    logger.info("LLM loaded successfully.")
    return hf_pipeline


def get_llm() -> HuggingFacePipeline:
    """Returns a LangChain-compatible local LLM."""
    pipe = _load_pipeline()
    return HuggingFacePipeline(pipeline=pipe)


def generate_text(prompt: str, system_prompt: Optional[str] = None) -> str:
    """Direct text generation with optional system prompt."""
    pipe = _load_pipeline()
    tokenizer = pipe.tokenizer

    if hasattr(tokenizer, "apply_chat_template") and tokenizer.chat_template:
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        formatted = tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
    else:
        formatted = f"{system_prompt}\n\n{prompt}" if system_prompt else prompt

    result = pipe(formatted)
    return result[0]["generated_text"].strip()

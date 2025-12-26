"""
Minimal CLI inference script.

Usage:
  python -m src.infer --prompt "..." --max_new_tokens 128

Requirements implemented:
- Loads google/flan-t5-small base model
- Loads LoRA adapter from artifacts/lora_adapter (via PEFT)
- Works on CPU (slow is OK)
- Prints model answer only (no extra logging)
"""

from __future__ import annotations

import argparse

import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
from peft import PeftModel


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Minimal CLI inference for FLAN-T5 + LoRA.")
    p.add_argument("--prompt", type=str, required=True, help="Input prompt text.")
    p.add_argument("--max_new_tokens", type=int, default=128, help="Max tokens to generate.")
    p.add_argument(
        "--adapter_path",
        type=str,
        default="artifacts/lora_adapter",
        help="Path to the LoRA adapter directory.",
    )
    p.add_argument(
        "--model_name",
        type=str,
        default="google/flan-t5-small",
        help="Base model name or path.",
    )
    return p.parse_args()


def main() -> None:
    args = parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    tokenizer = AutoTokenizer.from_pretrained(args.model_name)
    base_model = AutoModelForSeq2SeqLM.from_pretrained(args.model_name)

    # Load LoRA adapter onto the base model
    model = PeftModel.from_pretrained(base_model, args.adapter_path)

    model.to(device)
    model.eval()

    inputs = tokenizer(args.prompt, return_tensors="pt")
    inputs = {k: v.to(device) for k, v in inputs.items()}

    with torch.inference_mode():
        output_ids = model.generate(
            **inputs,
            max_new_tokens=args.max_new_tokens,
        )

    text = tokenizer.decode(output_ids[0], skip_special_tokens=True)
    print(text)


if __name__ == "__main__":
    main()
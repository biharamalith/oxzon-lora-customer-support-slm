import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
from peft import PeftModel

model_name = "google/flan-t5-small"
adapter_path = "artifacts/lora_adapter"

print("Loading tokenizer and base model...")
tokenizer = AutoTokenizer.from_pretrained(model_name)
base = AutoModelForSeq2SeqLM.from_pretrained(model_name)

print("Loading fine-tuned adapter...")
ft = PeftModel.from_pretrained(base, adapter_path)

device = "cuda" if torch.cuda.is_available() else "cpu"
base = base.to(device)
ft = ft.to(device)

print(f"Using device: {device}\n")

# Test prompts
test_prompts = [
    "I'm getting 429 rate limit errors. How do I reduce them?",
    "I lost access to my account because my 2FA app was reset. What can I do?",
    "How do I rotate my API key without downtime?",
    "My usage dashboard shows zero usage but my app is being charged. Why?",
    "Webhook deliveries keep failing with [ERROR_CODE]. How can I debug it?",
    "Can you refund my last invoice? I was charged twice.",
    "I see 401 unauthorized when calling the API. What should I check?",
    "How can I add a teammate with read-only access in [WORKSPACE_NAME]?",
    "The status page is green but I'm seeing 5xx errors. Next steps?",
    "How do I export my data for compliance and delete my account?",
]

def generate(model, prompt, max_new_tokens=128):
    inp = tokenizer(f"Instruction: {prompt}\nResponse:", return_tensors="pt").to(device)
    out = model.generate(**inp, max_new_tokens=max_new_tokens)
    return tokenizer.decode(out[0], skip_special_tokens=True)

# Generate comparisons
print("Generating outputs for 10 prompts...\n")
rows = []
for i, p in enumerate(test_prompts, 1):
    print(f"[{i}/10] {p[:60]}...")
    base_out = generate(base, p)
    ft_out = generate(ft, p)
    rows.append((p, base_out, ft_out))

# Save to markdown
with open("outputs/sample_outputs.md", "w", encoding="utf-8") as f:
    f.write("# Sample Outputs (Base vs Fine-tuned)\n\n")
    for i, (p, b, t) in enumerate(rows, 1):
        f.write(f"## {i}. Prompt\n\n{p}\n\n")
        f.write("### Base model\n\n")
        f.write(f"{b}\n\n")
        f.write("### Fine-tuned (LoRA)\n\n")
        f.write(f"{t}\n\n---\n\n")

print("\n✅ Saved outputs/sample_outputs.md")
print("Check the file to see base vs fine-tuned comparisons!")
import json

config_path = "artifacts/lora_adapter/adapter_config.json"

# Read the config
with open(config_path, 'r') as f:
    config = json.load(f)

# Keep only essential LoRA parameters compatible with older peft versions
essential_config = {
    "base_model_name_or_path": config["base_model_name_or_path"],
    "bias": config.get("bias", "none"),
    "fan_in_fan_out": config.get("fan_in_fan_out", False),
    "inference_mode": config.get("inference_mode", True),
    "init_lora_weights": config.get("init_lora_weights", True),
    "lora_alpha": config["lora_alpha"],
    "lora_dropout": config["lora_dropout"],
    "peft_type": config["peft_type"],
    "r": config["r"],
    "target_modules": config["target_modules"],
    "task_type": config["task_type"],
}

print("Original keys:", len(config))
print("Essential keys:", len(essential_config))
print("\nRemoved keys:")
for key in config:
    if key not in essential_config:
        print(f"  - {key}")

# Save cleaned config
with open(config_path, 'w') as f:
    json.dump(essential_config, f, indent=2)

print("\n✅ Fixed adapter_config.json with minimal essential config")
print("Now run: python generate_samples.py")
"""Local-only Qwen comparison. Requires a separately obtained compatible base."""
import argparse
import hashlib
import json
from pathlib import Path
from compare_selector import requests


def load(base, adapter, digest):
    import torch
    from transformers import AutoTokenizer, Qwen3_5ForConditionalGeneration
    from peft import PeftModel
    from safetensors.torch import load_file

    weights = base / "model.safetensors-00001-of-00001.safetensors"
    with weights.open("rb") as src:
        if hashlib.file_digest(src, "sha256").hexdigest() != digest:
            raise ValueError("Base checksum mismatch")
    config = json.loads((adapter / "adapter_config.json").read_bytes())
    tokenizer = AutoTokenizer.from_pretrained(base, local_files_only=True, trust_remote_code=False)
    model = Qwen3_5ForConditionalGeneration.from_pretrained(
        base, local_files_only=True, use_safetensors=True, dtype=torch.bfloat16,
        trust_remote_code=False)
    # Force the specified local base. Never follow a remote path from the adapter.
    model = PeftModel.from_pretrained(model, adapter, local_files_only=True).eval()
    params = dict(model.named_parameters())
    saved = load_file(adapter / "adapter_model.safetensors")
    for name, tensor in saved.items():
        key = name.removesuffix(".weight") + ".default.weight"
        if key not in params or not torch.equal(params[key].detach().cpu(), tensor.float()):
            raise ValueError("Adapter parameter did not load exactly: " + name)
    print("Loaded", len(saved), "adapter tensors for", config["base_model_name_or_path"], flush=True)
    return tokenizer, model


def infer(tokenizer, model, prompt):
    import torch
    text = tokenizer.apply_chat_template([{"role": "user", "content": prompt}],
        tokenize=False, add_generation_prompt=True, enable_thinking=False)
    inputs = tokenizer(text, add_special_tokens=False, return_tensors="pt")
    with torch.inference_mode():
        output = model.generate(**inputs, max_new_tokens=8, do_sample=False,
                                pad_token_id=tokenizer.pad_token_id)
    return tokenizer.decode(output[0, inputs.input_ids.shape[1]:], skip_special_tokens=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("adapter", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--clips", type=Path, help="Freeze the reviewed cue inventory for a custom run")
    parser.add_argument("--requests", type=Path, help="Optional label-free prompt JSONL for offline cue review")
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    parser.add_argument("--limit", type=int, default=300, choices=range(1,301), metavar="1..300")
    args = parser.parse_args()
    if not args.output.resolve().is_relative_to((Path(__file__).resolve().parents[1] / ".local").resolve()):
        parser.error("Choose a fresh output directory under .local")
    args.output.mkdir(parents=True, exist_ok=False)
    tokenizer, model = load(args.base, args.adapter, args.sha256)
    metadata = dict(base_sha256=args.sha256, split="custom" if args.requests else args.split,
                    adapter_sha256=hashlib.sha256((args.adapter/"adapter_model.safetensors").read_bytes()).hexdigest())
    if args.clips:
        metadata["clips_sha256"] = hashlib.sha256(args.clips.read_bytes()).hexdigest()
    (args.output/"run.json").write_text(json.dumps(metadata, indent=2), encoding="utf8")
    with (args.output/"base.jsonl").open("x") as base, (args.output/"tuned.jsonl").open("x") as tuned:
        rows = requests(args.split)
        if args.requests:
            rows = (json.loads(line) for line in args.requests.read_text(encoding="utf8").splitlines())
        for i, row in enumerate(rows):
            if row["prompt_sha256"] != hashlib.sha256(row["prompt"].encode()).hexdigest():
                raise ValueError("Request fingerprint mismatch")
            if i >= args.limit:
                break
            with model.disable_adapter():
                plain = infer(tokenizer, model, row["prompt"])
            learned = infer(tokenizer, model, row["prompt"])
            for stream, answer in [(base, plain), (tuned, learned)]:
                print(json.dumps(dict(prompt_sha256=row["prompt_sha256"], output=answer)), file=stream, flush=True)
            print("Completed pair", i+1, flush=True)


if __name__ == "__main__":
    main()

"""Import only inert LoRA data into a new local directory. No remote code."""
import argparse
import hashlib
import json
from pathlib import Path
import tarfile

FILES = {"adapter_config.json": 128000, "adapter_model.safetensors": 128000000,
         "trainer_state.json": 1000000, "config.json": 128000}


def unpack(source, target):
    import zstandard
    from safetensors import safe_open
    target = target.resolve()
    if not target.is_relative_to((Path(__file__).resolve().parents[1] / ".local").resolve()):
        raise ValueError("Use a fresh directory under .local")
    target.mkdir(parents=True, exist_ok=False)
    with source.open("rb") as raw, zstandard.ZstdDecompressor(max_window_size=134217728).stream_reader(raw) as stream:
        with tarfile.open(fileobj=stream, mode="r|") as archive:
            for member in archive:
                name = member.name.removeprefix("./")
                if name not in FILES:
                    continue
                if not member.isfile() or not 0 < member.size <= FILES[name]:
                    raise ValueError("Unexpected adapter member")
                with (target / name).open("xb") as out:
                    out.write(archive.extractfile(member).read())
    config = json.loads((target / "adapter_config.json").read_bytes())
    state = json.loads((target / "trainer_state.json").read_bytes())
    weights = target / "adapter_model.safetensors"
    if config["peft_type"] != "LORA" or state["global_step"] != state["max_steps"]:
        raise ValueError("Expected completed LoRA run")
    with safe_open(weights, framework="numpy") as tensors:
        keys = set(tensors.keys())
        if not keys:
            raise ValueError("Empty adapter")
        for key in keys:
            stem, side, suffix = key.rsplit(".", 2)
            if side not in ("lora_A", "lora_B") or suffix != "weight":
                raise ValueError("Unexpected tensor")
            a, b = [tensors.get_slice(stem + ".lora_" + s + ".weight").get_shape() for s in "AB"]
            if len(a) != 2 or len(b) != 2 or a[0] != config["r"] or b[1] != config["r"]:
                raise ValueError("Rank mismatch")
    print(config["base_model_name_or_path"], "rank", config["r"], "steps", state["global_step"],
          "tensors", len(keys), "sha256", hashlib.sha256(weights.read_bytes()).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    unpack(args.source, args.target)


"""
Check if checkpoint is actually being loaded into the model
"""
import torch
from sam3.model_builder import build_sam3_image_model, download_ckpt_from_hf
from iopath.common.file_io import g_pathmgr

# Download checkpoint
print("Downloading checkpoint...")
checkpoint_path = download_ckpt_from_hf()
print(f"Checkpoint path: {checkpoint_path}")

# Load checkpoint file
print("\nLoading checkpoint file...")
with g_pathmgr.open(checkpoint_path, "rb") as f:
    ckpt = torch.load(f, map_location="cpu", weights_only=True)

if "model" in ckpt and isinstance(ckpt["model"], dict):
    ckpt = ckpt["model"]

print(f"Checkpoint keys (first 20): {list(ckpt.keys())[:20]}")
print(f"Total keys in checkpoint: {len(ckpt.keys())}")

# Check for detector keys
detector_keys = [k for k in ckpt.keys() if "detector" in k]
print(f"\nDetector keys in checkpoint: {len(detector_keys)}")
print(f"Sample detector keys: {detector_keys[:5]}")

# Build model WITHOUT checkpoint
print("\n" + "="*70)
print("Building model WITHOUT loading checkpoint...")
model_no_ckpt = build_sam3_image_model(load_from_HF=False)

# Check a specific weight before loading
sample_key = 'backbone.vision_backbone.trunk.patch_embed.proj.weight'
weight_before = model_no_ckpt.state_dict()[sample_key].clone()
print(f"Weight '{sample_key}' before loading:")
print(f"  Mean: {weight_before.mean().item():.6f}")
print(f"  Std: {weight_before.std().item():.6f}")
print(f"  Min: {weight_before.min().item():.6f}")
print(f"  Max: {weight_before.max().item():.6f}")

# Build model WITH checkpoint
print("\n" + "="*70)
print("Building model WITH loading checkpoint...")
model_with_ckpt = build_sam3_image_model(load_from_HF=True)

weight_after = model_with_ckpt.state_dict()[sample_key]
print(f"Weight '{sample_key}' after loading:")
print(f"  Mean: {weight_after.mean().item():.6f}")
print(f"  Std: {weight_after.std().item():.6f}")
print(f"  Min: {weight_after.min().item():.6f}")
print(f"  Max: {weight_after.max().item():.6f}")

if torch.allclose(weight_before, weight_after):
    print("\n✗ PROBLEM: Weights are IDENTICAL - checkpoint NOT loaded properly!")
else:
    print("\n✓ Weights are different - checkpoint loaded successfully")

# Check if text encoder has weights
print("\n" + "="*70)
print("Checking text encoder...")
text_encoder_keys = [k for k in model_with_ckpt.state_dict().keys() if 'text' in k.lower()]
if text_encoder_keys:
    sample_text_key = text_encoder_keys[0]
    text_weight = model_with_ckpt.state_dict()[sample_text_key]
    print(f"Text encoder sample weight '{sample_text_key}':")
    print(f"  Mean: {text_weight.mean().item():.6f}")
    print(f"  Std: {text_weight.std().item():.6f}")
    if text_weight.std().item() < 0.01:
        print("  ✗ WARNING: Very low std deviation - might not be properly initialized")
    else:
        print("  ✓ Reasonable weight distribution")
else:
    print("✗ No text encoder weights found!")

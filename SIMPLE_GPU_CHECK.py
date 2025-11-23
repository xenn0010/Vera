# ========================================
# GPU & SYSTEM INFO - Single Cell Version
# Paste this into your Jupyter notebook
# ========================================

import torch
import platform
import sys
import subprocess

print("="*70)
print("SYSTEM & GPU INFORMATION")
print("="*70)

# System Info
print(f"\n📋 SYSTEM")
print(f"  Platform: {platform.platform()}")
print(f"  Python: {sys.version.split()[0]}")
print(f"  PyTorch: {torch.__version__}")

# GPU Detection
print(f"\n🎮 GPU STATUS")
print(f"  CUDA Available: {torch.cuda.is_available()}")

if torch.cuda.is_available():
    print(f"  GPU Count: {torch.cuda.device_count()}")

    for i in range(torch.cuda.device_count()):
        print(f"\n  --- GPU {i} ---")
        gpu_name = torch.cuda.get_device_name(i)
        props = torch.cuda.get_device_properties(i)

        print(f"  Name: {gpu_name}")
        print(f"  Memory: {props.total_memory / 1e9:.2f} GB")
        print(f"  Compute: {props.major}.{props.minor}")
        print(f"  Multiprocessors: {props.multi_processor_count}")

        # Detect GPU type
        if 'AMD' in gpu_name or 'MI' in gpu_name or 'Radeon' in gpu_name:
            print(f"  Type: 🔴 AMD GPU (ROCm)")
        elif 'NVIDIA' in gpu_name or 'Tesla' in gpu_name or 'GeForce' in gpu_name:
            print(f"  Type: 🟢 NVIDIA GPU (CUDA)")
        else:
            print(f"  Type: ❓ Unknown")

# Backend Version
print(f"\n⚙️  BACKEND")
if hasattr(torch.version, 'hip') and torch.version.hip:
    print(f"  ROCm Version: {torch.version.hip}")
    print(f"  Backend: AMD ROCm")
elif torch.version.cuda:
    print(f"  CUDA Version: {torch.version.cuda}")
    print(f"  Backend: NVIDIA CUDA")
else:
    print(f"  Backend: CPU Only")

# Try system commands
print(f"\n🔧 SYSTEM TOOLS")
try:
    result = subprocess.run(['nvidia-smi', '--query-gpu=name,memory.total', '--format=csv,noheader'],
                          capture_output=True, text=True, timeout=3)
    if result.returncode == 0:
        print(f"  nvidia-smi: ✓ {result.stdout.strip()}")
    else:
        print(f"  nvidia-smi: Not available")
except:
    print(f"  nvidia-smi: Not found")

try:
    result = subprocess.run(['rocm-smi', '--showproductname'],
                          capture_output=True, text=True, timeout=3)
    if result.returncode == 0:
        print(f"  rocm-smi: ✓ Available")
    else:
        print(f"  rocm-smi: Not available")
except:
    print(f"  rocm-smi: Not found")

# Performance test
if torch.cuda.is_available():
    import time
    print(f"\n⚡ PERFORMANCE TEST")

    device = torch.device('cuda')
    size = 5000

    # GPU test
    a = torch.randn(size, size, device=device)
    b = torch.randn(size, size, device=device)
    torch.cuda.synchronize()

    start = time.time()
    c = torch.matmul(a, b)
    torch.cuda.synchronize()
    gpu_time = time.time() - start

    # CPU test
    a_cpu = torch.randn(size, size)
    b_cpu = torch.randn(size, size)

    start = time.time()
    c_cpu = torch.matmul(a_cpu, b_cpu)
    cpu_time = time.time() - start

    print(f"  Matrix mult ({size}x{size}):")
    print(f"    GPU: {gpu_time:.4f}s")
    print(f"    CPU: {cpu_time:.4f}s")
    print(f"    Speedup: {cpu_time/gpu_time:.1f}x")

# Summary
print(f"\n{'='*70}")
print("SUMMARY")
print("="*70)

if torch.cuda.is_available():
    gpu_name = torch.cuda.get_device_name(0)
    memory = torch.cuda.get_device_properties(0).total_memory / 1e9

    backend = "Unknown"
    if hasattr(torch.version, 'hip') and torch.version.hip:
        backend = f"ROCm {torch.version.hip}"
    elif torch.version.cuda:
        backend = f"CUDA {torch.version.cuda}"

    print(f"✓ {gpu_name}")
    print(f"✓ {memory:.1f} GB Memory")
    print(f"✓ {backend}")
    print(f"✓ PyTorch {torch.__version__}")
    print(f"\n🚀 Ready for GPU-accelerated computing!")
else:
    print("✗ No GPU available - CPU only mode")

print("="*70)

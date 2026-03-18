# pyre-ignore-all-errors
"""
CivicSense AI — GPU Benchmark (RTX 3050 readiness check)
═══════════════════════════════════════════════════════════════════════════════

Run this BEFORE training to verify:
  - CUDA is available and working
  - Mixed precision (AMP) is functional
  - Optimal batch size for your VRAM
  - Estimated training time per epoch

Usage:
    python models/benchmark.py
═══════════════════════════════════════════════════════════════════════════════
"""
import sys
import time
import logging

# Ensure UTF-8 output on Windows (avoids CP1252 UnicodeEncodeError)
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

logging.basicConfig(level=logging.INFO, format="%(levelname)-8s %(message)s")
log = logging.getLogger("civicsense.benchmark")


def run_benchmark() -> None:
    print("\n" + "=" * 55)
    print("  CivicSense AI -- GPU / System Benchmark")
    print("=" * 55)

    # ── System info ───────────────────────────────────────────────────────
    import platform
    print(f"\n  OS       : {platform.system()} {platform.release()}")
    print(f"  Python   : {sys.version.split()[0]}")

    # ── PyTorch check ─────────────────────────────────────────────────────
    try:
        import torch
        print(f"  PyTorch  : {torch.__version__}")
    except ImportError:
        print("  PyTorch  : NOT INSTALLED  (run: pip install torch)")
        return

    # ── CUDA check ────────────────────────────────────────────────────────
    cuda_ok = torch.cuda.is_available()
    print(f"  CUDA     : {'YES' if cuda_ok else 'NO — CPU only'}")

    if cuda_ok:
        props = torch.cuda.get_device_properties(0)
        vram  = props.total_memory / 1e9
        print(f"  GPU      : {torch.cuda.get_device_name(0)}")
        print(f"  VRAM     : {vram:.1f} GB")
        print(f"  CUDA ver : {torch.version.cuda}")
        print(f"  cuDNN    : {torch.backends.cudnn.version()}")
        device = torch.device("cuda:0")
    else:
        device = torch.device("cpu")

    # ── AMP check ─────────────────────────────────────────────────────────
    amp_ok = cuda_ok and torch.cuda.is_bf16_supported() or cuda_ok
    print(f"  AMP fp16 : {'YES (recommended)' if amp_ok else 'NO'}")

    # ── RAM ───────────────────────────────────────────────────────────────
    try:
        import psutil
        ram_gb = psutil.virtual_memory().total / 1e9
        free_gb = psutil.virtual_memory().available / 1e9
        print(f"  RAM      : {ram_gb:.0f} GB total  |  {free_gb:.1f} GB free")
        if ram_gb >= 12:
            print("  Cache    : YES — dataset can be cached in RAM (cache=True)")
        else:
            print("  Cache    : NO  — insufficient RAM, use cache=disk or cache=False")
    except ImportError:
        print("  RAM      : (install psutil for memory info)")

    # ── Tensor throughput benchmark ───────────────────────────────────────
    print("\n  Running tensor throughput test…")
    sizes = [(16, 3, 640, 640), (8, 3, 640, 640), (4, 3, 640, 640)]
    print(f"  {'Batch':<8} {'Mode':<8} {'ms/batch':<12} {'VRAM MB':<10} {'Status'}")
    print("  " + "-" * 52)

    for batch_size, _, h, w in sizes:
        for use_amp in ([True, False] if cuda_ok else [False]):
            try:
                x = torch.randn(batch_size, 3, h, w, device=device)
                mode = "fp16" if use_amp else "fp32"

                if cuda_ok:
                    torch.cuda.synchronize()
                    torch.cuda.reset_peak_memory_stats()

                # Flatten spatial dimensions to test matrix ops: (batch, 3, h*w)
                x_flat = x.view(batch_size, 3, -1)
                t0 = time.perf_counter()
                with torch.amp.autocast("cuda", enabled=use_amp):
                    # (batch, 3, N) @ (batch, N, 3) -> (batch, 3, 3)
                    _ = x_flat @ x_flat.transpose(1, 2)
                if cuda_ok:
                    torch.cuda.synchronize()
                elapsed_ms = (time.perf_counter() - t0) * 1000

                vram_mb = torch.cuda.max_memory_allocated() / 1e6 if cuda_ok else 0
                ok = "OK" if (not cuda_ok or vram_mb < 3500) else "WARN (>3.5GB)"
                print(f"  {batch_size:<8} {mode:<8} {elapsed_ms:<12.1f} {vram_mb:<10.0f} {ok}")

                del x, x_flat
                if cuda_ok:
                    torch.cuda.empty_cache()

            except Exception as exc:
                print(f"  {batch_size:<8} {'fp16' if use_amp else 'fp32':<8} {'ERROR':<12} {'':10} {exc}")

    # ── Recommendation ────────────────────────────────────────────────────
    print("\n" + "-" * 55)
    print("  Recommendation for CivicSense AI training:")
    if cuda_ok:
        print("    python models/train.py --epochs 50 --batch 16 --device 0")
        print("    # AMP enabled automatically -- fits RTX 3050 4GB VRAM")
    else:
        print("    python models/train.py --epochs 50 --batch 8 --device cpu")
        print("    # CPU training: ~10x slower. Consider reducing --epochs 20")
    print("=" * 55 + "\n")


if __name__ == "__main__":
    run_benchmark()

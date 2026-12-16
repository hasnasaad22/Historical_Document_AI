"""Colab host only. Never change the running kernel's ML or numeric libraries."""

import hashlib
import subprocess
import sys
import time
import traceback
from pathlib import Path

BASE = Path(__file__).resolve().parent


def run(args):
    print(" ".join(map(str, args)), flush=True)
    for n in range(3):
        try:
            subprocess.run(list(map(str, args)), check=True, timeout=1200)
            return
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            if n == 2:
                raise
            time.sleep(4 * 2**n)


def compatible():
    try:
        result = subprocess.check_output(
            [
                "nvidia-smi",
                "--query-gpu=name,driver_version,memory.total,memory.free",
                "--format=csv,noheader",
            ],
            text=True,
            timeout=15,
        )
        print(result)
        v = result.splitlines()[0].split(",")[1].strip()
        return tuple(map(int, v.split("."))) >= (550, 54, 14)
    except (OSError, subprocess.SubprocessError, IndexError, ValueError) as e:
        print("GPU check unavailable", e)
        return False


def install(tag, steps, signature):
    folder = Path("/content") / ("hda_" + tag)
    exe = folder / "bin/python"
    key = hashlib.sha256((signature + str(steps)).encode()).hexdigest()
    flag = folder / ".ready"
    if exe.exists() and flag.exists() and flag.read_text() == key:
        return exe
    if not exe.exists() and sys.version_info[:2] == (3, 12):
        # Some managed kernels ship without ensurepip.
        result = subprocess.run([sys.executable, "-m", "venv", folder], timeout=180)
        if result.returncode:
            print("Kernel venv unavailable. Trying an isolated uv environment.")
    if not exe.exists() or subprocess.run([exe, "-m", "pip", "--version"]).returncode:
        tools = Path("/content/hda_tools")
        uv = tools / "bin/uv"
        if not uv.exists():
            run(
                [
                    sys.executable,
                    "-m",
                    "pip",
                    "install",
                    "--target",
                    tools,
                    "uv==0.8.22",
                ]
            )
        run([uv, "venv", "--allow-existing", "--seed", "--python", "3.12", folder])
    for step in steps:
        run(
            [
                exe,
                "-m",
                "pip",
                "install",
                "--disable-pip-version-check",
                "--retries",
                "3",
                "--timeout",
                "120",
                *step,
            ]
        )
    run([exe, "-m", "pip", "check"])
    flag.write_text(key)
    return exe


def setup(config):
    print("Host Python", sys.version)
    ok = compatible()
    gpu = ok and config["device"] != "cpu"
    if config["device"] == "gpu" and not gpu:
        raise RuntimeError("Request a compatible GPU runtime or select cpu.")
    req = BASE / "requirements.txt"
    cpu = ["paddlepaddle==3.2.2"]
    cuda = [
        "paddlepaddle-gpu==3.2.2",
        "--find-links",
        "https://www.paddlepaddle.org.cn/packages/stable/cu126/paddlepaddle-gpu/",
    ]

    def build(use_gpu):
        constraints = (
            BASE / "config" / ("linux-cuda.txt" if use_gpu else "linux-cpu.txt")
        )
        exe = install(
            "cuda" if use_gpu else "cpu",
            [[*(cuda if use_gpu else cpu), "-r", req, "-c", constraints]],
            req.read_text() + constraints.read_text(),
        )
        run(
            [
                exe,
                "-c",
                "import paddle; paddle.set_device('"
                + ("gpu:0" if use_gpu else "cpu")
                + "');print(paddle.ones([1]))",
            ]
        )
        return exe

    try:
        exe = build(gpu)
    except subprocess.SubprocessError:
        if not gpu or config["device"] != "auto":
            raise
        traceback.print_exc()
        print("CUDA setup failed. Using the same models on CPU in auto mode.")
        gpu = False
        exe = build(False)
    if config["enable_kraken"]:
        try:
            install("kraken", [["kraken==7.3"]], "catmus")
        except subprocess.SubprocessError:
            traceback.print_exc()
    if config["enable_vlm"] and gpu:
        try:
            install(
                "vlm",
                [
                    [
                        "torch==2.6.0",
                        "torchvision==0.21.0",
                        "--index-url",
                        "https://download.pytorch.org/whl/cu124",
                    ],
                    [
                        "transformers==4.51.3",
                        "accelerate==1.6.0",
                        "pillow==11.3.0",
                        "numpy==1.26.4",
                    ],
                ],
                "qwen",
            )
        except subprocess.SubprocessError:
            traceback.print_exc()
    print("Isolated Python", exe, "No kernel package replacement or restart required.")
    return exe

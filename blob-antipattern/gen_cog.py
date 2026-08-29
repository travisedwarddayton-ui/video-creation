"""Generative beats for the short — FLUX art-directed keyframes + CogVideoX-5b-I2V motion.
Swaps vLLM off the 4090, renders, restores vLLM (broll-poc house pattern).
Outputs: out/cog_hook.mp4, out/cog_archive.mp4, out/cog_vault.mp4 (720x480@8fps, 49f)
"""
import gc, os, pathlib, subprocess, time
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
import torch
from PIL import Image

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "out"
FLUX = "/mnt/projects/dev/broll-poc/models/FLUX.1-dev"
COG = "/mnt/projects/dev/broll-poc/models/CogVideoX-5b-I2V"
PHOTO = "/mnt/projects/dev/ring-quest/out/frames/IMG_5811.png"
VLLM_CMD = ("/mnt/projects/dev/local-llm-server/.venv/bin/python "
            "/mnt/projects/dev/local-llm-server/.venv/bin/vllm serve "
            "cyankiwi/Qwen3-30B-A3B-Instruct-2507-AWQ-4bit --host 0.0.0.0 --port 8000 "
            "--quantization compressed-tensors --dtype auto --gpu-memory-utilization 0.90 "
            "--max-model-len 16384 --served-model-name qwen3-30b")

def log(m): print(f"[{time.strftime('%H:%M:%S')}] {m}", flush=True)

log("stopping vLLM…")
subprocess.run("pkill -f 'vllm serve' ; pkill -f 'VLLM::EngineCore'", shell=True)
for _ in range(60):
    used = (torch.cuda.mem_get_info()[1] - torch.cuda.mem_get_info()[0]) / 1e9
    if used < 2.0:
        break
    time.sleep(2)
log("GPU free")

# ── FLUX keyframes (nf4 recipe) ────────────────────────────────────────────────
need_arch = not (OUT / "kf_archive.png").exists()
need_vault = not (OUT / "kf_vault.png").exists()
if need_arch or need_vault:
    from diffusers import (FluxPipeline, FluxImg2ImgPipeline, FluxTransformer2DModel,
                           BitsAndBytesConfig as DiffBnb)
    from transformers import T5EncoderModel, BitsAndBytesConfig as TfBnb
    log("loading FLUX nf4…")
    dq = DiffBnb(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.bfloat16)
    tr = FluxTransformer2DModel.from_pretrained(FLUX, subfolder="transformer",
                                                quantization_config=dq, torch_dtype=torch.bfloat16)
    tq = TfBnb(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.bfloat16)
    te2 = T5EncoderModel.from_pretrained(FLUX, subfolder="text_encoder_2",
                                         quantization_config=tq, torch_dtype=torch.bfloat16)
    if need_arch:
        pipe = FluxPipeline.from_pretrained(FLUX, transformer=tr, text_encoder_2=te2,
                                            torch_dtype=torch.bfloat16)
        pipe.vae.enable_slicing(); pipe.vae.enable_tiling(); pipe.enable_model_cpu_offload()
        pipe.set_progress_bar_config(disable=True)
        img = pipe(prompt=("inside a colossal dark data archive: endless vertical rows of glowing "
                           "amber glass slabs like server pages, receding into black depths, thin "
                           "gold light seams, deep teal-navy atmosphere, volumetric haze, "
                           "cinematic sci-fi interior, photorealistic, moody"),
                   guidance_scale=3.5, num_inference_steps=50, width=720, height=480,
                   generator=torch.Generator("cpu").manual_seed(11)).images[0]
        img.save(OUT / "kf_archive.png"); log("kf_archive done")
        del pipe
        gc.collect(); torch.cuda.empty_cache()
    if need_vault:
        pipe2 = FluxImg2ImgPipeline.from_pretrained(FLUX, transformer=tr, text_encoder_2=te2,
                                                    torch_dtype=torch.bfloat16)
        pipe2.vae.enable_slicing(); pipe2.vae.enable_tiling(); pipe2.enable_model_cpu_offload()
        pipe2.set_progress_bar_config(disable=True)
        src = Image.open(PHOTO).convert("RGB").resize((720, 405)).crop((0, 0, 720, 405))
        canvas = Image.new("RGB", (720, 480), (10, 30, 42)); canvas.paste(src, (0, 37))
        img = pipe2(prompt=("a treasured photograph displayed whole inside a luminous glass vault "
                            "in a pristine bright archive hall, soft cyan-teal glow, floating "
                            "gently, museum lighting, protective aura, cinematic, photorealistic"),
                    image=canvas, strength=0.72, guidance_scale=3.5, num_inference_steps=50,
                    width=720, height=480,
                    generator=torch.Generator("cpu").manual_seed(12)).images[0]
        img.save(OUT / "kf_vault.png"); log("kf_vault done")
        del pipe2
    del tr, te2
    gc.collect(); torch.cuda.empty_cache()

# ── CogVideoX motion ───────────────────────────────────────────────────────────
JOBS = [
    ("cog_hook", PHOTO,
     "Golden mermaid fountain statues pouring sparkling water into a turquoise pool, water flows "
     "and shimmers continuously, gentle ripples spread, fish glint beneath the surface, slow "
     "cinematic push-in, serene, photographic, no sudden movement."),
    ("cog_archive", str(OUT / "kf_archive.png"),
     "Slow steady cinematic dolly forward through an endless dark archive of glowing amber glass "
     "slabs, volumetric haze drifts, gold light seams pulse faintly, deep shadows, ominous calm."),
    ("cog_vault", str(OUT / "kf_vault.png"),
     "A photograph floats gently inside a luminous glass vault, soft cyan glow pulses slowly, "
     "dust motes drift in bright museum light, slow reverent push-in, calm and protective."),
]
todo = [(n, s, p) for n, s, p in JOBS if not (OUT / f"{n}.mp4").exists()]
if todo:
    from diffusers import CogVideoXImageToVideoPipeline
    from diffusers.utils import export_to_video
    log("loading CogVideoX-5b-I2V…")
    pipe = CogVideoXImageToVideoPipeline.from_pretrained(COG, torch_dtype=torch.bfloat16)
    pipe.enable_model_cpu_offload()
    pipe.vae.enable_slicing(); pipe.vae.enable_tiling()
    pipe.set_progress_bar_config(disable=True)
    for name, src, prompt in todo:
        img = Image.open(src).convert("RGB").resize((720, 480))
        t0 = time.time()
        frames = pipe(image=img, prompt=prompt, num_inference_steps=50, num_frames=49,
                      guidance_scale=6.0, generator=torch.Generator().manual_seed(7)).frames[0]
        export_to_video(frames, str(OUT / f"{name}.mp4"), fps=8)
        log(f"{name} done in {(time.time()-t0)/60:.1f} min")
    del pipe
    gc.collect(); torch.cuda.empty_cache()

log("restoring vLLM…")
subprocess.Popen(VLLM_CMD, shell=True, stdout=open(OUT / "vllm_restore.log", "w"),
                 stderr=subprocess.STDOUT, start_new_session=True)
log("GEN DONE")

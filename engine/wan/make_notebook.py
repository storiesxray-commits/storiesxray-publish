"""Free AI-video pilot (owner 24/12/2026: "necesito que sea gratis"): Wan 2.2 TI2V-5B (Apache 2.0) on Kaggle's free T4 x2.
  python3 engine/wan/make_notebook.py    -> engine/wan/xr063_pilot.ipynb
Not yet run on a real GPU: the notebook starts with a 1-second test clip on purpose."""
import json, os
LOOK = ("Cinematic live-action film still in motion, 35mm lens, shallow depth of field, deep graphite and cold blue night, one single warm practical light, "
        "real skin texture, natural film grain, slow motivated camera move, continuous fluid natural body motion, realistic weight and physics. ")
NEG = ("text, letters, subtitles, watermark, logo, cartoon, 3d render, plastic skin, extra fingers, deformed hands, deformed face, extra limbs, "
       "frozen, static image, jitter, flicker, flash, fast cuts, overexposed, low quality")
S = [ # id, start, end, prompt (what happens, body first, then camera)
 ("bed1", 0.00, 3.10, "A young woman lies on her side in bed in the dark, her face lit only by the phone in her hand. Her eyes stop, she swallows, her thumb hovers over the screen without touching it. The camera pushes in slowly towards her eyes."),
 ("bed2", 3.10, 6.20, "The same young woman in a dark bedroom drops the phone face down on the sheet, rolls onto her back, exhales and covers her eyes with her forearm. The sheet folds under her arm. The camera drifts sideways."),
 ("writer1", 6.20, 8.80, "A woman in a grey t-shirt paces barefoot across a dark kitchen, turns, bites her thumbnail, glances at a phone lying on the table. Warm lamp behind her, long shadows. The camera tracks with her."),
 ("writer2", 8.80, 11.45, "A woman grabs a phone from a kitchen table, lifts it to her face, her shoulders tense, her mouth opens in worry, her other hand goes into her hair. The camera moves in from the side."),
 ("letters1", 11.45, 14.80, "Close-up of two hands slowly tearing open a sealed paper envelope on a dark wooden table under a warm lamp, the paper bends and rips, tiny fibres fall. The camera moves down closer."),
 ("letters2", 14.80, 18.10, "A man standing by a rainy window at night reads a letter, closes his eyes, his shoulders drop and he breathes out in relief, his arm lowers slowly. Rain runs down the glass. The camera circles gently."),
 ("lab1", 18.10, 22.30, "A quiet research laboratory at night, a volunteer in a chair rests his arm on a table while a researcher in a white coat calmly fastens a soft strap with a small sensor around his wrist. The camera glides past glass equipment in the foreground."),
 ("lab2", 22.30, 26.50, "Close-up of a man's hand resting on a laboratory table, a small sensor strapped to the wrist, the fingers tense, tap twice and curl slowly. A soft monitor glow moves on the skin. The camera slides along the table."),
 ("lab3", 26.50, 30.70, "A coin spins fast on a dark metal table, wobbles, loses speed in a natural decaying spin, reflections sweeping over it, a nervous man out of focus leaning forward behind it. Low camera, slow push in."),
 ("lab4", 30.70, 34.98, "Close portrait of a man in a dark laboratory waiting, a drop of sweat moves down his temple, he blinks, his jaw tightens, his eyes follow something off camera. The camera pushes in very slowly."),
 ("glass1", 38.20, 42.40, "Over the shoulder of a young woman sitting on the edge of her bed at night, she picks up her phone, the screen light rises on her face and hands, she leans forward. The camera rises slowly behind her."),
 ("glass2", 42.40, 46.60, "Close-up of a young woman's face lit by a phone, her eyes dart left and right, her eyebrows rise, she holds her breath, then half smiles in surprise. Tiny natural head movement. The camera drifts closer."),
 ("glass3", 46.60, 50.80, "A young woman sets a phone down on a bedside table, turns her head to the window, the curtain moves in the breeze and cold dawn light grows on her shoulders. The camera pulls back slowly."),
 ("glass4", 50.80, 54.79, "A phone lies alone face up on a bedside table, its screen dims and goes dark, a young woman out of focus behind it stands up and walks away to a brightening window. The camera pushes slowly towards the dark glass."),
]
def frames(a, b): return min(121, 4 * max(12, -(-int((b - a + .5) * 24) // 4)) + 1)     # 4k+1 frames, half a second of handle for the edit
SHOTS = [dict(id=i, prompt=LOOK + p, frames=frames(a, b), seed=6300 + k) for k, (i, a, b, p) in enumerate(S)]
C1 = "!pip -q install -U diffusers transformers accelerate ftfy imageio imageio-ffmpeg"
C2 = f'''import json, os, gc, time, torch, numpy as np, imageio
assert torch.cuda.device_count() >= 2, "En Settings > Accelerator elegi GPU T4 x2"
MID = "Wan-AI/Wan2.2-TI2V-5B-Diffusers"; OUT = "/kaggle/working/clips"; os.makedirs(OUT, exist_ok=True)
NEG = {json.dumps(NEG)}
SHOTS = json.loads({json.dumps(json.dumps(SHOTS))})'''
C3 = '''# 1) texts first, then the text model leaves the GPU
from transformers import AutoTokenizer, UMT5EncoderModel
tok = AutoTokenizer.from_pretrained(MID, subfolder="tokenizer")
enc = UMT5EncoderModel.from_pretrained(MID, subfolder="text_encoder", torch_dtype=torch.bfloat16).to("cuda:0").eval()
@torch.no_grad()
def embed(t, L=512):
    x = tok([t], padding="max_length", max_length=L, truncation=True, return_tensors="pt"); n = int(x.attention_mask.sum())
    h = enc(x.input_ids.to("cuda:0"), x.attention_mask.to("cuda:0")).last_hidden_state.float().cpu(); h[:, n:] = 0; return h
E = {s["id"]: embed(s["prompt"]) for s in SHOTS}; N = embed(NEG)
del enc; gc.collect(); torch.cuda.empty_cache()'''
C4 = '''# 2) video model on GPU 0, decoder on GPU 1
from diffusers import WanPipeline, AutoencoderKLWan
vae = AutoencoderKLWan.from_pretrained(MID, subfolder="vae", torch_dtype=torch.float32).to("cuda:1"); vae.enable_tiling()
pipe = WanPipeline.from_pretrained(MID, text_encoder=None, tokenizer=None, vae=None, torch_dtype=torch.float16) if False else WanPipeline.from_pretrained(MID, text_encoder=None, tokenizer=None, vae=vae, torch_dtype=torch.float16)
pipe.transformer.to("cuda:0")
type(pipe)._execution_device = property(lambda self: torch.device("cuda:0"))
@torch.no_grad()
def make(s, frames=None, steps=40):
    p = f"{OUT}/{s['id']}.mp4" if frames is None else f"{OUT}/_test.mp4"
    if frames is None and os.path.exists(p): return print("ya estaba", s["id"])
    t = time.time(); half = lambda x: x.to("cuda:0", torch.float16)
    z = pipe(prompt_embeds=half(E[s["id"]]), negative_prompt_embeds=half(N), height=1280, width=704, num_frames=frames or s["frames"], num_inference_steps=steps,
             guidance_scale=5.0, generator=torch.Generator("cpu").manual_seed(s["seed"]), output_type="latent").frames
    assert torch.isfinite(z).all(), "La imagen salio rota (NaN): avisale a Claude con este mensaje"
    m = torch.tensor(vae.config.latents_mean).view(1, -1, 1, 1, 1).to(z.device); d = torch.tensor(vae.config.latents_std).view(1, -1, 1, 1, 1).to(z.device)
    v = vae.decode((z.float() * d + m).to("cuda:1", torch.float32)).sample[0].float().clamp(-1, 1).add(1).mul(127.5).byte().permute(1, 2, 3, 0).cpu().numpy()
    imageio.mimwrite(p, v, fps=24, codec="libx264", quality=None, output_params=["-crf", "12", "-pix_fmt", "yuv420p"]); print(s["id"], len(v), "cuadros", round((time.time() - t) / 60, 1), "min"); torch.cuda.empty_cache()'''
C4 = C4.replace('WanPipeline.from_pretrained(MID, text_encoder=None, tokenizer=None, vae=None, torch_dtype=torch.float16) if False else ', '')
C5 = '''# 3) one-second test, then every shot (finished ones are skipped)
make(SHOTS[0], frames=25, steps=20)
for s in SHOTS: make(s)
import shutil; shutil.make_archive("/kaggle/working/xr063_clips", "zip", OUT); print("LISTO: descarga xr063_clips.zip")'''
nb = dict(nbformat=4, nbformat_minor=5, metadata=dict(kernelspec=dict(name="python3", display_name="Python 3", language="python"), kaggle=dict(accelerator="nvidiaTeslaT4", isGpuEnabled=True, isInternetEnabled=True)),
          cells=[dict(cell_type="markdown", id="c0", metadata={}, source="# Stories X-Ray: piloto gratis\nSettings: **GPU T4 x2** e **Internet ON**. Despues, **Save Version > Save & Run All**.")] +
                [dict(cell_type="code", id=f"c{i+1}", metadata={}, outputs=[], execution_count=None, source=c) for i, c in enumerate((C1, C2, C3, C4, C5))])
json.dump(nb, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "xr063_pilot.ipynb"), "w"), indent=1, ensure_ascii=False)
print(len(SHOTS), "clips", round(sum(s["frames"] for s in SHOTS) / 24, 1), "s")

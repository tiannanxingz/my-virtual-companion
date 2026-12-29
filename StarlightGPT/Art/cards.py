"""Local ComfyUI, standard SDXL checkpoint. Dry run unless --queue."""
import argparse, json, urllib.request

subjects = {
    "Claw": "a single sweeping spectral dragon claw carving three violet arcs through dark stone",
    "Wing": "a pale lavender dragon wing folded into a shield, sparks bouncing off pearl scales",
    "Stargaze": "a tiny constellation reflected in a floating silver crystal above an open palm",
    "Breath": "an ivory dragon exhaling a torrent of violet starlight diagonally across the sky",
}

def graph(model, name, seed):
    def node(kind, **args):
        return dict(class_type=kind, inputs=args)
    return {
        "1": node("CheckpointLoaderSimple", ckpt_name=model),
        "2": node("CLIPTextEncode", clip=["1",1], text=subjects[name]+", fantasy card illustration, painterly gouache, ink contours, midnight blue, silver and lavender, bold centered silhouette, strong contrast, full bleed"),
        "3": node("CLIPTextEncode", clip=["1",1], text="text, watermark, signature, border, frame, typography, logo"),
        "4": node("EmptyLatentImage", width=1152, height=896, batch_size=1),
        "5": node("KSampler", model=["1",0], positive=["2",0], negative=["3",0], latent_image=["4",0], seed=seed, steps=26, cfg=6, sampler_name="euler", scheduler="normal", denoise=1),
        "6": node("VAEDecode", samples=["5",0], vae=["1",2]),
        "7": node("SaveImage", images=["6",0], filename_prefix="StarlightGPT/"+name),
    }

def api(path, body=None):
    req = urllib.request.Request("http://127.0.0.1:8188/"+path,
        None if body is None else json.dumps(body).encode(), {"Content-Type":"application/json"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--model")
    p.add_argument("--queue", action="store_true")
    args = p.parse_args()
    info = api("object_info")
    missing = {v["class_type"] for v in graph("", "Claw", 1).values()} - info.keys()
    if missing:
        p.error("Missing nodes: "+str(missing))
    models = info["CheckpointLoaderSimple"]["input"]["required"]["ckpt_name"][0]
    print("Installed checkpoints:", models)
    if args.queue:
        if not args.model or args.model not in models:
            p.error("Specify an installed SDXL checkpoint with --model")
        for seed, name in enumerate(subjects, 1729):
            print(name, api("prompt", {"prompt":graph(args.model,name,seed)})["prompt_id"])

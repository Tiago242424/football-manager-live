#!/usr/bin/env python3
"""Writes the ComfyUI workflows (API format) for the texture tiles behind the 3D assets: comfy/workflows/atlas-NN.json.

    python3 tools/asset3d/make_workflows.py

One material per picture: a diffusion model does not lay out a clean grid, so tiles are generated one by one and
tools/asset3d/pack_atlas.py joins them (and makes them repeat without a seam). Core ComfyUI nodes only.
The three model file names below are the only thing to check on the Mac: set them to the int8 Z-Image Turbo and
fp4 Qwen3-4B files the room workflows already load.
"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
UNET, CLIP, VAE = "z_image_turbo_int8_convrot.safetensors", "qwen_3_4b_fp4_mixed.safetensors", "ae.safetensors"   # names as published in Comfy-Org/z_image_turbo (6.2 GB, 3.48 GB)
STYLE = "flat material texture photographed straight on from directly above, fills the whole frame edge to edge, even soft studio light, no shadows, no vignette, no perspective, no objects, no text, no logos, no people"
NEG = "text, letters, logo, watermark, border, frame, perspective, horizon, shadow, vignette, object, hands, face"
TILES = [
    # id, file, w, h, seed, used by, prompt
    ("01", "walnut", 1024, 1024, 410101, "trophy plinths, office 3D hero desk", "Dark polished walnut wood, straight fine grain running left to right, satin varnish, rich brown"),
    ("02", "brass-plate", 1024, 1024, 410102, "trophy plaques, cup engraving bands", "Brushed brass metal plate, fine horizontal brushing lines, warm gold, clean and unmarked"),
    ("03", "kit-fabric", 1024, 1024, 410103, "player shirts and shorts (multiplied by the kit colour, so it must stay neutral)", "Football shirt polyester fabric, tight micro mesh knit weave seen very close, plain light grey, completely uniform colour"),
    ("04", "grass", 1024, 1024, 410104, "pitch close-ups, training props", "Football pitch turf, short dense mown grass, healthy mid green, uniform blades, no lines, no bare patches"),
    ("05", "crowd", 1280, 720, 410105, "stand crowd cards (tinted towards club colours)", "Stylised illustration of a packed football stand seen from the front, many rows of simple faceless spectator figures in plain light grey clothes, some with arms raised and scarves held up, painterly flat shapes, not photographic"),
    ("06", "adboard", 1280, 720, 410106, "pitch-side boards (sponsor words are drawn on top by the game)", "Blank pitch-side advertising board panel, matte dark navy printed vinyl with a subtle diagonal weave and faint lighter band across the middle, completely empty"),
    ("07", "concrete", 1024, 1024, 410107, "stand structure, tunnel, steps", "Cast concrete stadium wall, smooth grey, faint formwork lines and light weathering"),
    ("08", "seats", 1024, 1024, 410108, "empty seat rows (tinted to club colours)", "Rows of plain moulded plastic stadium seats seen straight from the front, light grey, tidy regular grid, five rows, no numbers"),
    # round 2 (props): every tile is neutral where the game tints it
    ("09", "silver-plate", 1024, 1024, 410109, "cup and super cup: engraved bands and plaques", "Polished silver metal plate with very fine circular brushing, cool grey, clean and unmarked"),
    ("10", "dark-stone", 1024, 1024, 410110, "continental cup base", "Polished black marble slab with thin sparse white veins, deep black, glossy"),
    ("11", "ball-leather", 1024, 1024, 410111, "football, ball bag balls (multiplied by the panel colour)", "Football panel synthetic leather seen very close, fine pebbled grain, plain off-white, completely uniform colour"),
    ("12", "nylon", 1024, 1024, 410112, "bibs, ball bag, corner flag (tinted to club colours)", "Lightweight nylon ripstop sports fabric seen very close, small square grid weave, plain light grey, completely uniform colour"),
    ("13", "vinyl", 1024, 1024, 410113, "treatment bed upholstery, dugout seats (tinted to club colours)", "Smooth padded vinyl upholstery seen very close, faint leather grain, plain light grey, completely uniform colour"),
    ("14", "powder-coat", 1024, 1024, 410114, "goal frames, dugout frame, filing cabinet, floodlight housing", "Powder-coated steel surface seen very close, fine even orange-peel texture, plain mid grey, completely uniform colour"),
    ("15", "whiteboard-pitch", 1280, 720, 410115, "tactics board face (magnets and lines stay geometry)", "Green magnetic tactics board surface, flat even mid green with faint mowing stripes running top to bottom, completely empty, no lines, no markings"),
    ("16", "cone-plastic", 1024, 1024, 410116, "cones, marker discs, mannequin (tinted to club colours)", "Moulded matte polyethylene plastic seen very close, faint fine stipple, plain light grey, completely uniform colour"),
]
def workflow(prompt, w, h, seed, name):
    return {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": UNET, "weight_dtype": "default"}, "_meta": {"title": "Z-Image Turbo (int8)"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": CLIP, "type": "lumina2", "device": "default"}, "_meta": {"title": "Qwen3-4B text encoder (fp4)"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": VAE}},
        "4": {"class_type": "ModelSamplingAuraFlow", "inputs": {"model": ["1", 0], "shift": 3.0}},
        "5": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": prompt + ". " + STYLE}, "_meta": {"title": "Prompt"}},
        "6": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": NEG}, "_meta": {"title": "Negative (ignored at cfg 1; kept for non-turbo runs)"}},
        "7": {"class_type": "EmptySD3LatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}},
        "8": {"class_type": "KSampler", "inputs": {"model": ["4", 0], "positive": ["5", 0], "negative": ["6", 0], "latent_image": ["7", 0], "seed": seed, "steps": 9, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}},
        "9": {"class_type": "VAEDecode", "inputs": {"samples": ["8", 0], "vae": ["3", 0]}},
        "10": {"class_type": "SaveImage", "inputs": {"images": ["9", 0], "filename_prefix": "fml/atlas/" + name}}}
if __name__ == "__main__":
    out = os.path.join(ROOT, "comfy", "workflows"); os.makedirs(out, exist_ok=True); man = []
    for i, name, w, h, seed, use, prompt in TILES:
        f = f"atlas-{i}.json"; json.dump(workflow(prompt, w, h, seed, name), open(os.path.join(out, f), "w"), indent=1)
        man.append({"workflow": "comfy/workflows/" + f, "tile": name, "size": [w, h], "seed": seed, "used_by": use, "prompt": prompt + ". " + STYLE, "save_as": f"art/3d/tex/src/{name}.png"})
    json.dump({"models": {"unet": UNET, "text_encoder": CLIP, "vae": VAE}, "after": "python3 tools/asset3d/pack_atlas.py trophy && python3 tools/asset3d/build_all.py --atlas art/3d/tex/atlas-trophy.jpg", "note": "Tiles 01-02 feed the trophy atlas today. Tiles 09-16 are queued for the round-2 props, which ship with flat-colour slots until a props atlas is packed (docs/research/3d-assets.md).", "tiles": man}, open(os.path.join(out, "manifest-atlas.json"), "w"), indent=1)
    print(len(TILES), "workflows written to comfy/workflows/")

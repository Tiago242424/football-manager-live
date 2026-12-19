"""Build one ComfyUI UI-format workflow that renders many images on one Queue press.
python3 tools/comfy/make_ui_batch.py <template-ui.json> <jobs.json> <out-ui.json>
template: a UI workflow with shared nodes 1-4 and per-image chains (CLIPTextEncode, ConditioningZeroOut, EmptySD3LatentImage, KSampler, VAEDecode, SaveImage)."""
import json, sys, copy
T = json.load(open(sys.argv[1])); J = json.load(open(sys.argv[2])); jobs = J["jobs"]
nodes = {n["id"]: n for n in T["nodes"]}; shared = [nodes[i] for i in (1, 2, 3, 4)]
chain = [nodes[i] for i in range(5, 11)]  # template chain for one image
out = {k: T[k] for k in T if k not in ("nodes", "links")}; NN, LL = [copy.deepcopy(n) for n in shared], []
for n in NN:
    for o in n.get("outputs", []): o["links"] = []
nid, lid = 10, 0
def link(a, ai, b, bi, typ):
    global lid; lid += 1; LL.append([lid, a["id"], ai, b["id"], bi, typ])
    a["outputs"][ai]["links"].append(lid); b["inputs"][bi]["link"] = lid
S = {n["id"]: n for n in NN}
for i in S[4].get("inputs", []): i["link"] = None
link(S[1], 0, S[4], 0, "MODEL")
for k, j in enumerate(jobs):
    c = [copy.deepcopy(n) for n in chain]
    for n in c:
        nid += 1; n["id"] = nid; n["pos"] = [800 + (k % 6) * 420, (k // 6) * 900 + (chain.index(next(x for x in chain if x["type"] == n["type"]))) * 140]
        for o in n.get("outputs", []): o["links"] = []
        for i in n.get("inputs", []): i["link"] = None
    te, zo, la, ks, vd, sv = c
    te["widgets_values"] = [j["prompt"]]; la["widgets_values"] = [j["size"][0], j["size"][1], 1]
    w = list(ks["widgets_values"]); w[0] = j["seed"]; ks["widgets_values"] = w; sv["widgets_values"] = ["fml/feat/" + j["id"]]
    NN.extend(c)
    link(S[2], 0, te, 0, "CLIP"); link(te, 0, zo, 0, "CONDITIONING")
    link(S[4], 0, ks, 0, "MODEL"); link(te, 0, ks, 1, "CONDITIONING"); link(zo, 0, ks, 2, "CONDITIONING"); link(la, 0, ks, 3, "LATENT")
    link(ks, 0, vd, 0, "LATENT"); link(S[3], 0, vd, 1, "VAE"); link(vd, 0, sv, 0, "IMAGE")
out["nodes"], out["links"], out["last_node_id"], out["last_link_id"] = NN, LL, nid, lid
json.dump(out, open(sys.argv[3], "w")); print(len(jobs), "images,", len(NN), "nodes,", lid, "links")

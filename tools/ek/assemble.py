"""Rebuild the voice files from saved workbench results, then trim silence and pace them.
usage: python3 assemble.py <tool-result file> [...]   (the files saved by the chunk calls)"""
import json, sys, re, base64, io, tarfile, os, subprocess, glob
B = os.path.dirname(os.path.abspath(__file__))
parts = {}
for p in sys.argv[1:]:
    out = json.load(open(p))["data"]["stdout"]
    for m in re.finditer(r"CH(\d+):([A-Za-z0-9+/=]+):END", out):
        parts[int(m.group(1))] = m.group(2)
n = max(parts) + 1
missing = [i for i in range(n) if i not in parts]
if missing: sys.exit(f"missing chunks {missing}")
raw = f"{B}/vo_raw"; os.makedirs(raw, exist_ok=True); os.makedirs(f"{B}/vo", exist_ok=True)
tarfile.open(fileobj=io.BytesIO(base64.b64decode("".join(parts[i] for i in range(n))))).extractall(raw)
kinds = {}
for sp in glob.glob(f"{B}/scripts/*.json"):
    r = json.load(open(sp))
    for i, l in enumerate(r["lines"]): kinds[f"{r['id']}_{i}"] = l["k"]
for f in sorted(glob.glob(f"{raw}/*.opus")):
    name = os.path.basename(f)[:-5]
    tempo = "1.0" if kinds.get(name) == "sk" else "1.12"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-af",
        f"silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,atempo={tempo}",
        "-ar", "48000", "-ac", "1", f"{B}/vo/{name}.wav"], check=True)
    print(name, kinds.get(name))

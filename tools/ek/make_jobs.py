"""Print the base64 voice-job list for one or more reel scripts (paste it into remote_tts.py)."""
import json, sys, base64
jobs = []
for p in sys.argv[1:]:
    r = json.load(open(p))
    for i, l in enumerate(r["lines"]):
        if l["k"] == "turn":
            continue  # the turn beat is a silent on-screen flash
        if l["k"] == "sk":
            jobs.append([f"{r['id']}_{i}", "hi-IN-MadhurNeural", "-18%", l["sa"].replace("ऽ", "").strip(" ।") + "॥"])
        else:
            jobs.append([f"{r['id']}_{i}", "hi-IN-SwaraNeural", "+6%", l["hi"]])
print(base64.b64encode(json.dumps(jobs, ensure_ascii=False).encode()).decode())

# Run inside COMPOSIO_REMOTE_WORKBENCH (it has internet; this workspace can't reach the voice service).
# Replace JOBS_B64 with the output of make_jobs.py. Free Microsoft neural voices, native Hindi.
import json, base64, os, subprocess, tarfile, asyncio
subprocess.run("pip install -q edge-tts imageio-ffmpeg", shell=True)
import edge_tts, imageio_ffmpeg
ff = imageio_ffmpeg.get_ffmpeg_exe()
jobs = json.loads(base64.b64decode("JOBS_B64"))
D = "/mnt/files/ek_vo"; os.system(f"rm -rf {D}; mkdir -p {D}")
async def one(n, v, r, t):
    for _ in range(3):
        try:
            await edge_tts.Communicate(t, v, rate=r).save(f"{D}/{n}.mp3"); break
        except Exception as e: err = e
    subprocess.run([ff, "-v", "error", "-y", "-i", f"{D}/{n}.mp3", "-ac", "1", "-c:a", "libopus", "-b:a", "28k", f"{D}/{n}.opus"])
await asyncio.gather(*[one(*j) for j in jobs])
with tarfile.open("/mnt/files/ek_vo.tar", "w") as t:
    for j in jobs: t.add(f"{D}/{j[0]}.opus", arcname=f"{j[0]}.opus")
B = base64.b64encode(open("/mnt/files/ek_vo.tar", "rb").read()).decode()
CH = 36000; N = (len(B) + CH - 1) // CH
print(len(jobs), "files;", N, "chunks")
# Then, one workbench call per chunk i (set _save_result_to_file=true so it lands in a local file):
#   print(f"CH{i}:" + B[i*CH:(i+1)*CH] + ":END")

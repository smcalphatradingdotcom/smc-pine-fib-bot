"""Runs on Kaggle (GPU T4 x2): animates pictures with LTX-2.5. Speech shots are lip-synced to our own voice file.
The engine is AIQUEST Academy's public notebook, fetched from its own page at a fixed version and used without its web page."""
import json, os, re, subprocess, sys, time, urllib.request, shutil
JOBS = json.loads(r'''@@JOBS@@''')
RAW = "https://raw.githubusercontent.com/smcalphatradingdotcom/smc-pine-fib-bot/vajraverse-voice/"
NB = "https://raw.githubusercontent.com/TeamAIQ/Colab-notebooks/c87d4237f55aebf26954a655fa696be55e35b642/kaggle_notebooks/ltx-2-5-22b-distilled-lip-sync-avatar-audio.ipynb"
os.makedirs("/kaggle/tmp/w", exist_ok=True); os.chdir("/kaggle/tmp/w")
cells = ["".join(c["source"]) for c in json.load(urllib.request.urlopen(NB))["cells"] if c["cell_type"] == "code"]
exec(compile(cells[0], "setup", "exec"), {"__name__": "setup"})
code = cells[1]; a = code.index("RUN_SCRIPT_CODE = r'''") + len("RUN_SCRIPT_CODE = r'''"); eng = code[a:code.index("\n'''\n", a)]
eng = eng[:eng.index('print("🌐 Starting the public links')]
json.dump(JOBS, open("jobs.json", "w"))
eng += '''
import json as _j, shutil as _s, urllib.request as _u
RAW = %r
def _get(p, to):
    for k in range(20):
        try: open(to, "wb").write(_u.urlopen(RAW + p + "?t=%%d" %% time.time(), timeout=120).read()); return to
        except Exception as e: print("waiting for", p, e); time.sleep(30)
    raise RuntimeError("missing " + p)
res = {}
for name, j in _j.load(open(os.path.join(WORK_DIR, "jobs.json"))).items():
    t0 = time.time()
    try:
        im = Image.open(_get(j["image"], "/kaggle/tmp/i.png")).convert("RGB")
        if j.get("audio"):
            v, st = generate_avatar(j["prompt"], im, _get(j["audio"], "/kaggle/tmp/a.wav"), j.get("res", "480p (recommended)"), 20, 0, 8, j.get("seed", 7), True, j.get("sync", 1.0))
        else:
            v, st = generate_video(j["prompt"], im, None, j["seconds"], j.get("res", "480p (recommended)"), "9:16 Portrait", 8, j.get("seed", 7))
        if v: _s.copy(v, "/kaggle/working/" + name + ".mp4")
        res[name] = dict(ok=bool(v), seconds=round(time.time() - t0), note=str(st)[:400])
    except Exception as e:
        traceback.print_exc(); res[name] = dict(ok=False, note=str(e)[:400])
    print("JOB", name, res[name], flush=True); _j.dump(res, open("/kaggle/working/result.json", "w"), ensure_ascii=False, indent=1)
os._exit(0)
''' % RAW
open("run_ltx25.py", "w", encoding="utf-8").write(eng)
env = dict(os.environ, LTX25_MODE="a2v", PYTHONWARNINGS="ignore", TQDM_DISABLE="1", PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True", LTX25_MODELS_DIR="/kaggle/tmp/ltx25_models")
rc = subprocess.run([sys.executable, "-u", "run_ltx25.py"], env=env, stdout=open("/kaggle/working/engine.txt", "w"), stderr=subprocess.STDOUT).returncode
t = open("/kaggle/working/engine.txt", encoding="utf-8", errors="replace").read(); t = "\n".join(l.split("\r")[-1] for l in t.splitlines()); open("/kaggle/working/engine.txt", "w").write(t[-60000:]); print(t[-6000:]); print("engine exit", rc)

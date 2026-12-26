"""GitHub side: sends each new ai/motion/*.json to Kaggle, waits, and brings the clips back to ai/out/<name>/."""
import json, os, pathlib, subprocess, time
U = os.environ["KAGGLE_USERNAME"].strip(); log = []
def k(*a): r = subprocess.run(["kaggle", *a], capture_output=True, text=True); return (r.stdout + r.stderr).strip()
for f in sorted(pathlib.Path("ai/motion").glob("*.json")):
    J = json.loads(f.read_text("utf-8")); o = pathlib.Path("ai/out") / f.stem; todo = {n: j for n, j in J.items() if not (o / (n + ".mp4")).exists()}
    if not todo: continue
    d = pathlib.Path("/tmp/k") / f.stem; d.mkdir(parents=True, exist_ok=True); slug = "vajraverse-" + f.stem
    (d / "main.py").write_text(open("kaggle_run.py", encoding="utf-8").read().replace("@@JOBS@@", json.dumps(todo, ensure_ascii=True)), "utf-8")
    json.dump(dict(id=f"{U}/{slug}", title=slug, code_file="main.py", language="python", kernel_type="script", is_private=True, enable_gpu=True, enable_internet=True, dataset_sources=[], competition_sources=[], kernel_sources=[]), open(d / "kernel-metadata.json", "w"))
    log.append(k("kernels", "push", "-p", str(d), "--accelerator", "NvidiaTeslaT4")); t0 = time.time(); s = ""
    print(log[-1], flush=True)
    if "error" in log[-1].lower() and "successfully" not in log[-1].lower(): continue
    while time.time() - t0 < 5 * 3600:
        time.sleep(25); n = k("kernels", "status", f"{U}/{slug}")
        if n != s: s = n; log.append(f"{int(time.time()-t0)}s {s}"); print(log[-1], flush=True)
        if any(w in s.lower() for w in ("complete", "error", "cancel")) and "running" not in s.lower(): break
    o.mkdir(parents=True, exist_ok=True); log.append(k("kernels", "output", f"{U}/{slug}", "-p", str(o))[-600:])
    for x in o.glob("*.log"):
        try: t = "".join(r.get("data", "") for r in json.loads(x.read_text("utf-8")))
        except Exception: t = x.read_text("utf-8", "replace")
        (o / "kaggle_log.txt").write_text(t[-20000:], "utf-8"); x.unlink()
pathlib.Path("ai/motion_log.txt").write_text("\n".join(log).replace(U, "USER"), "utf-8")

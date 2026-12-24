import base64, json, os, pathlib, re, sys, time, urllib.request, urllib.error
KEY = os.environ.get("SARVAM_API_KEY") or sys.exit("SARVAM_API_KEY secret is not set")
D = pathlib.Path("lesson01/v2")
LINES = json.loads((D / "script.json").read_text("utf-8"))
def tts(sp, text, pace, pitch, loud):
    body = dict(text=text, language_code="te-IN", model="bulbul:v4-flash", speaker=sp, pace=pace, pitch=pitch, loudness=loud, temperature=0.85, speech_sample_rate=48000)
    rq = urllib.request.Request("https://api.sarvam.ai/text-to-speech", json.dumps(body).encode(), {"Content-Type": "application/json", "api-subscription-key": KEY})
    for k in range(4):
        try: return base64.b64decode(json.load(urllib.request.urlopen(rq, timeout=90))["audios"][0])
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(8)
    raise RuntimeError("rate limited")
try: tts("list_please", "a", 1, 0, 1); names = []
except urllib.error.HTTPError as e:
    msg = e.read().decode("utf-8", "replace"); names = sorted(set(re.findall(r"[a-z]+(?:_[a-z0-9]+)+", msg)))
te = [n for n in names if "_te_" in n or "_ente_" in n]
(D / "speakers.txt").write_text("\n".join(te) + "\n--all--\n" + "\n".join(names)); print("telugu", te)
FULL = ["shubh_enhi_ads", "tarun_te_narration"]
for sp in dict.fromkeys(FULL + te):
    out = D / sp; out.mkdir(exist_ok=True)
    for i, l in enumerate(LINES):
        if sp not in FULL and i not in (0, 1, 11): continue
        try: (out / f"{i:02}.wav").write_bytes(tts(sp, *l))
        except urllib.error.HTTPError as e: print(sp, i, e.code, e.read()[:300]); break

import base64, json, os, pathlib, subprocess, sys, time, uuid, urllib.request, urllib.error
KEY = os.environ.get("SARVAM_API_KEY") or sys.exit("SARVAM_API_KEY secret is not set")
D = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "morning/s1"); H = {"api-subscription-key": KEY}
def call(rq):
    for k in range(5):
        try: return json.load(urllib.request.urlopen(rq, timeout=90))
        except urllib.error.HTTPError as e:
            if e.code != 429:
                m = f"ERR {e.code} {e.read()[:300]!r}"; print(m)
                with open(D / "errors.txt", "a") as fh: fh.write(m + "\n")
                return None
            time.sleep(8)
def tts(sp, text, pace, pitch, loud):
    b = dict(text=text, language_code="te-IN", model="bulbul:v4-flash", speaker=sp, pace=pace, pitch=pitch, loudness=loud, temperature=0.85, speech_sample_rate=24000)
    r = call(urllib.request.Request("https://api.sarvam.ai/text-to-speech", json.dumps(b).encode(), {**H, "Content-Type": "application/json"}))
    return r and base64.b64decode(r["audios"][0])
def save48(wav, path):
    # Sarvam v4-flash answers 500 for 48000 Hz (since Jan 2027); the reel renderers need 48 kHz mono, so convert here
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "pipe:0", "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(path)], input=wav, check=True)
def stt(wav):
    q = uuid.uuid4().hex; f = lambda n, v: f'--{q}\r\nContent-Disposition: form-data; name="{n}"\r\n\r\n{v}\r\n'.encode()
    b = f("model", "saaras:v3") + f("language_code", "te-IN") + f'--{q}\r\nContent-Disposition: form-data; name="file"; filename="a.wav"\r\nContent-Type: audio/wav\r\n\r\n'.encode() + wav + f"\r\n--{q}--\r\n".encode()
    r = call(urllib.request.Request("https://api.sarvam.ai/speech-to-text", b, {**H, "Content-Type": f"multipart/form-data; boundary={q}"}))
    return r and r.get("transcript")
res = {}
for sp in ["chiranjeevi_te_stories"]:
    (D / sp).mkdir(parents=True, exist_ok=True)
    for name, l in json.loads((D / "takes.json").read_text("utf-8")).items():
        w = tts(sp, *l)
        if w: save48(w, D / sp / f"{name}.wav"); res[f"{sp}/{name}"] = [l[0], stt(w)]
D.mkdir(parents=True, exist_ok=True); (D / "stt.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), "utf-8")

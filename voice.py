"""Makes the Vajraverse voice lines listed in <folder>/takes.json with Sarvam."""
import base64, json, os, pathlib, sys, time, urllib.request, urllib.error
KEY = os.environ.get("SARVAM_API_KEY") or sys.exit("SARVAM_API_KEY secret is not set")
D = pathlib.Path(sys.argv[1]); errs = []
for name, (sp, text, pace, pitch, loud, *more) in json.loads((D / "takes.json").read_text("utf-8")).items():
    opt = more[0] if more else {}
    if (D / f"{name}.wav").exists(): continue  # keep takes already made
    body = dict(text=text, language_code="te-IN", model="bulbul:v4-flash", speaker=sp, pace=pace, pitch=pitch, loudness=loud, temperature=1.0 if D.name.startswith("emo") else 0.85, speech_sample_rate=48000)
    body.update(opt)
    for k in range(5):
        rq = urllib.request.Request("https://api.sarvam.ai/text-to-speech", json.dumps(body).encode(), {"Content-Type": "application/json", "api-subscription-key": KEY})
        try:
            (D / f"{name}.wav").write_bytes(base64.b64decode(json.load(urllib.request.urlopen(rq, timeout=90))["audios"][0])); break
        except urllib.error.HTTPError as e:
            if e.code != 429: errs.append(f"{name} {e.code} {e.read()[:300]!r}"); break
            time.sleep(8)
(D / "errors.txt").write_text("\n".join(errs), "utf-8")

# what the voice really says, line by line
import uuid
out = json.loads((D / "stt.json").read_text("utf-8")) if (D / "stt.json").exists() else {}
for w in sorted(D.glob("*.wav")):
    if w.stem in out: continue
    q = uuid.uuid4().hex; f = lambda n, v: f'--{q}\r\nContent-Disposition: form-data; name="{n}"\r\n\r\n{v}\r\n'.encode()
    b = f("model", "saaras:v3") + f("language_code", "te-IN") + f'--{q}\r\nContent-Disposition: form-data; name="file"; filename="a.wav"\r\nContent-Type: audio/wav\r\n\r\n'.encode() + w.read_bytes() + f"\r\n--{q}--\r\n".encode()
    try: out[w.stem] = json.load(urllib.request.urlopen(urllib.request.Request("https://api.sarvam.ai/speech-to-text", b, {"api-subscription-key": KEY, "Content-Type": f"multipart/form-data; boundary={q}"}), timeout=90)).get("transcript")
    except urllib.error.HTTPError as e: out[w.stem] = f"ERR {e.code}"
(D / "stt.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), "utf-8")

"""Makes the Vajraverse voice lines listed in <folder>/takes.json with Sarvam."""
import base64, json, os, pathlib, sys, time, urllib.request, urllib.error
KEY = os.environ.get("SARVAM_API_KEY") or sys.exit("SARVAM_API_KEY secret is not set")
D = pathlib.Path(sys.argv[1]); errs = []
for name, (sp, text, pace, pitch, loud) in json.loads((D / "takes.json").read_text("utf-8")).items():
    body = dict(text=text, language_code="te-IN", model="bulbul:v4-flash", speaker=sp, pace=pace, pitch=pitch, loudness=loud, temperature=0.85, speech_sample_rate=48000)
    for k in range(5):
        rq = urllib.request.Request("https://api.sarvam.ai/text-to-speech", json.dumps(body).encode(), {"Content-Type": "application/json", "api-subscription-key": KEY})
        try:
            (D / f"{name}.wav").write_bytes(base64.b64decode(json.load(urllib.request.urlopen(rq, timeout=90))["audios"][0])); break
        except urllib.error.HTTPError as e:
            if e.code != 429: errs.append(f"{name} {e.code} {e.read()[:300]!r}"); break
            time.sleep(8)
(D / "errors.txt").write_text("\n".join(errs), "utf-8")

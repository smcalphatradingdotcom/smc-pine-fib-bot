import base64, json, os, pathlib, sys, urllib.request, urllib.error
KEY = os.environ.get("SARVAM_API_KEY") or sys.exit("SARVAM_API_KEY secret is not set")
D = pathlib.Path("lesson01")
VOICES = [("bulbul:v4-flash", "shubh_enhi_ads"), ("bulbul:v3", "shubh"), ("bulbul:v3", "aditya"), ("bulbul:v3", "ishita"), ("bulbul:v3", "priya")]
LINES = json.loads((D / "script_sarvam.json").read_text("utf-8"))
ok = 0
for model, sp in VOICES:
    out = D / "sarvam" / sp; out.mkdir(parents=True, exist_ok=True)
    for i, (text, pace) in enumerate(LINES):
        body = dict(text=text, language_code="te-IN", model=model, speaker=sp, pace=pace, temperature=0.8, speech_sample_rate=48000)
        rq = urllib.request.Request("https://api.sarvam.ai/text-to-speech", json.dumps(body).encode(), {"Content-Type": "application/json", "api-subscription-key": KEY})
        try:
            r = json.load(urllib.request.urlopen(rq, timeout=90))
            (out / f"{i}.wav").write_bytes(base64.b64decode(r["audios"][0])); ok += 1
        except urllib.error.HTTPError as e:
            print(sp, i, e.code, e.read()[:600].decode("utf-8", "replace")); break
sys.exit(0 if ok else 1)

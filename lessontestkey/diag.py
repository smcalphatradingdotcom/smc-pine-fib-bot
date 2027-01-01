import json, os, urllib.request, urllib.error
K = os.environ["SARVAM_API_KEY"]; out = {"key_has_whitespace": K != K.strip(), "key_len": len(K)}
K = K.strip()
T = "నమస్తే! ఇది కొత్త వాయిస్ టెస్ట్."
def go(name, url, body):
    try:
        r = json.load(urllib.request.urlopen(urllib.request.Request(url, json.dumps(body).encode(), {"api-subscription-key": K, "Content-Type": "application/json"}), timeout=90))
        out[name] = "OK"
    except urllib.error.HTTPError as e: out[name] = f"{e.code} {e.read()[:300].decode('utf-8','replace')}"
    except Exception as e: out[name] = type(e).__name__
U = "https://api.sarvam.ai/text-to-speech"
T2 = json.load(open("lessontestkey/takes.json"))["00"][0]
B = dict(text=T, language_code="te-IN", model="bulbul:v4-flash", speaker="chiranjeevi_te_stories")
F = dict(pace=1.04, pitch=0.1, loudness=1.1, temperature=0.85, speech_sample_rate=48000)
go("plain", U, B)
go("full", U, {**B, **F})
go("full, lesson text", U, {**B, **F, "text": T2})
go("plain, lesson text", U, {**B, "text": T2})
for k in F: go("only " + k, U, {**B, k: F[k]})
for k in F: go("full minus " + k, U, {**B, **{a: b for a, b in F.items() if a != k}})
json.dump(out, open("lessontestkey/diag.json", "w"), ensure_ascii=False, indent=1); print(out)

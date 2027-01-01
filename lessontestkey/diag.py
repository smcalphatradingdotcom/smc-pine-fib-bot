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
go("v4-flash chiranjeevi plain", U, dict(text=T, language_code="te-IN", model="bulbul:v4-flash", speaker="chiranjeevi_te_stories"))
go("v4-flash shubh_ads-like default speaker", U, dict(text=T, language_code="te-IN", model="bulbul:v4-flash"))
go("v3 shubh", U, dict(text=T, target_language_code="te-IN", model="bulbul:v3", speaker="shubh"))
go("translate", "https://api.sarvam.ai/translate", dict(input="Hello", source_language_code="en-IN", target_language_code="te-IN"))
json.dump(out, open("lessontestkey/diag.json", "w"), ensure_ascii=False, indent=1); print(out)

"""Runs the jobs in ai/jobs/*.json with Agnes (pictures, video) and Gemini (acted voices). Results go to ai/out/<job>/. Finished ones are skipped."""
import base64, json, os, pathlib, time, urllib.request, urllib.error, uuid
AG=os.environ.get("AGNES_API_KEY",""); GE=os.environ.get("GEMINI_API_KEY",""); SA=os.environ.get("SARVAM_API_KEY","")
RAW="https://raw.githubusercontent.com/smcalphatradingdotcom/smc-pine-fib-bot/vajraverse-voice/"; H="https://apihub.agnes-ai.com"
log=[]
def call(url,body=None,hd={},t=300):
    rq=urllib.request.Request(url,json.dumps(body).encode() if body is not None else None,{"Content-Type":"application/json","User-Agent":"vajraverse",**hd}); return json.load(urllib.request.urlopen(rq,timeout=t))
def get(url): return urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"}),timeout=300).read()
U=lambda L:[x if x.startswith("http") else RAW+x for x in L]
def image(j,f):
    b=dict(model=j.get("model","agnes-image-2.5-flash"),prompt=j["prompt"],size=j.get("size","2K"),ratio=j.get("ratio","9:16"),extra_body=dict(response_format="url"))
    if j.get("images"): b["extra_body"]["image"]=U(j["images"])
    r=call(H+"/v1/images/generations",b,{"Authorization":"Bearer "+AG}); d=r["data"][0]
    f.with_suffix(".png").write_bytes(get(d["url"]) if d.get("url") else base64.b64decode(d["b64_json"]))
def video(j,f):
    b=dict(model="agnes-video-2.5-flash",prompt=j["prompt"],seconds=str(j.get("seconds",5)),mode=j.get("mode","reference"),size="720P")
    if b["mode"]!="keyframe": b["aspect_ratio"]="9:16"
    for k in("images","audios"):
        if j.get(k): b[k]=U(j[k])
    for k in("first_frame","last_frame"):
        if j.get(k): b[k]=U([j[k]])[0]
    if "seed" in j: b["seed"]=j["seed"]
    r=call(H+"/v1/videos",b,{"Authorization":"Bearer "+AG}); v=r.get("video_id") or r.get("id"); t0=time.time()
    while time.time()-t0<1500:
        time.sleep(20)
        try: s=call(f"{H}/agnesapi?video_id={v}&model_name=agnes-video-2.5-flash",None,{"Authorization":"Bearer "+AG})
        except urllib.error.HTTPError as e:
            if e.code in(429,500,502,503,504): continue
            raise
        if s.get("status")=="completed": f.with_suffix(".mp4").write_bytes(get(s["url"])); return
        if s.get("status")=="failed": raise RuntimeError("failed: "+str(s.get("error"))[:300])
    raise RuntimeError("timed out")
def voice(j,f):
    sp=j["voices"]; parts=[dict(text=t,speech_metadata=dict(style=st,**({"speaker":w} if len(sp)>1 else {}))) for w,t,st in j["lines"]]
    sc=dict(voiceConfig=dict(prebuiltVoiceConfig=dict(voiceName=list(sp.values())[0]))) if len(sp)==1 else dict(multiSpeakerVoiceConfig=dict(speakerVoiceConfigs=[dict(speaker=w,voiceConfig=dict(prebuiltVoiceConfig=dict(voiceName=n))) for w,n in sp.items()]))
    if j.get("plain"): parts=[dict(text="Say in Telugu, "+j["lines"][0][2]+": "+j["lines"][0][1])]   # older voice models: the direction goes in the text
    r=call("https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent"%j.get("model","gemini-3.8-flash-tts"),dict(contents=[dict(role="user",parts=parts)],generationConfig=dict(responseModalities=["AUDIO"],speechConfig=sc)),{"x-goog-api-key":GE})
    p=r["candidates"][0]["content"]["parts"][0]["inlineData"]; a=base64.b64decode(p["data"])
    if a[:4]!=b"RIFF":
        import struct; a=b"RIFF"+struct.pack("<I",36+len(a))+b"WAVEfmt "+struct.pack("<IHHIIHH",16,1,1,24000,48000,2,16)+b"data"+struct.pack("<I",len(a))+a
    f.with_suffix(".wav").write_bytes(a)
    if SA:
        q=uuid.uuid4().hex; g=lambda n,v:f'--{q}\r\nContent-Disposition: form-data; name="{n}"\r\n\r\n{v}\r\n'.encode()
        b=g("model","saaras:v3")+g("language_code","te-IN")+f'--{q}\r\nContent-Disposition: form-data; name="file"; filename="a.wav"\r\nContent-Type: audio/wav\r\n\r\n'.encode()+a+f"\r\n--{q}--\r\n".encode()
        try: f.with_suffix(".txt").write_text(json.load(urllib.request.urlopen(urllib.request.Request("https://api.sarvam.ai/speech-to-text",b,{"api-subscription-key":SA,"Content-Type":f"multipart/form-data; boundary={q}"}),timeout=90)).get("transcript") or "","utf-8")
        except Exception as e: f.with_suffix(".txt").write_text("not checked","utf-8")
def models(j,f):
    """Names of the Gemini voice models this key can use."""
    r=json.load(urllib.request.urlopen(urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models?pageSize=1000",headers={"x-goog-api-key":GE}),timeout=60))
    f.with_suffix(".txt").write_text("\n".join(m["name"] for m in r["models"] if "tts" in m["name"]),"utf-8")
def listen(j,f):
    """What is really said in a sound file (Sarvam speech to text)."""
    q=uuid.uuid4().hex; g=lambda n,v:f'--{q}\r\nContent-Disposition: form-data; name="{n}"\r\n\r\n{v}\r\n'.encode()
    a=pathlib.Path(j["file"]).read_bytes()
    b=g("model","saaras:v3")+g("language_code","te-IN")+f'--{q}\r\nContent-Disposition: form-data; name="file"; filename="a.wav"\r\nContent-Type: audio/wav\r\n\r\n'.encode()+a+f"\r\n--{q}--\r\n".encode()
    r=json.load(urllib.request.urlopen(urllib.request.Request("https://api.sarvam.ai/speech-to-text",b,{"api-subscription-key":SA,"Content-Type":f"multipart/form-data; boundary={q}"}),timeout=90))
    f.with_suffix(".txt").write_text(r.get("transcript") or "","utf-8")
import subprocess, threading
from concurrent.futures import ThreadPoolExecutor
JD=os.environ.get("JOBS","ai/jobs"); LF=pathlib.Path(JD+"_log.txt"); lock=threading.Lock()
def save(msg):
    """Log a line and push finished files straight away (on GitHub only)."""
    with lock:
        log.append(time.strftime("%H:%M ")+msg); print(log[-1],flush=True); LF.write_text("\n".join(log),"utf-8")
        if not os.environ.get("GITHUB_ACTIONS"): return
        g=lambda *a:subprocess.run(["git","-c","user.name=github-actions[bot]","-c","user.email=41898282+github-actions[bot]@users.noreply.github.com",*a],capture_output=True,text=True)
        g("add","ai/out",str(LF)); g("commit","-m",msg[:60])
        for k in range(4):
            g("pull","--rebase"); 
            if g("push").returncode==0: break
            time.sleep(4)
def one(stem,o,n,j):
    if any((o/(n+x)).exists() for x in(".png",".mp4",".wav",*((".txt",) if j["do"] in("listen","models") else ()))): return
    full=0; T=time.time(); m=""
    for k in range(400 if j["do"]=="video" else 4):
        t0=time.time()
        try: dict(image=image,video=video,voice=voice,listen=listen,models=models)[j["do"]](j,o/n); save(f"{stem}/{n} ok {t0-T:.0f}s in queue, {time.time()-t0:.0f}s work, busy {full}"); break
        except urllib.error.HTTPError as e:
            m=e.read()[:400].decode("utf-8","replace")
            for s in(AG,GE,SA): m=m.replace(s,"***") if s else m
            if e.code==503 and "queue_full" in m:
                full+=1
                if full in(1,60,200): save(f"{stem}/{n} queue full {full}")
                time.sleep(20); continue
            if e.code==429 and j['do']!='voice' and k<399:
                lim=locals().get('lim',0)+1
                if lim in(1,10,40): save(f"{stem}/{n} free rate limit, waiting ({lim})")
                if lim<60: time.sleep(120); continue
            save(f"{stem}/{n} {e.code} {m}")
            if k-full<4 and e.code in(429,500,502,503,504): time.sleep(35); continue
            break
        except Exception as e:
            save(f"{stem}/{n} {type(e).__name__} {str(e)[:300]}")
            if j["do"]=="video" and k-full<2: continue
            break
    else: save(f"{stem}/{n} gave up, queue full {full} times")
    time.sleep(j.get("wait",3))
with ThreadPoolExecutor(int(os.environ.get("PAR","1"))) as ex:
    for jf in sorted(pathlib.Path(JD).glob("*.json")):
        o=pathlib.Path("ai/out")/jf.stem; o.mkdir(parents=True,exist_ok=True)
        for n,j in json.loads(jf.read_text("utf-8")).items(): ex.submit(one,jf.stem,o,n,j)

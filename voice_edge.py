"""Fallback lesson voice (edge-tts te-IN-MohanNeural) when Sarvam has no credits.
python voice_edge.py lessonNN -> lessonNN/mohan/00.wav.. (48 kHz mono) + files.json"""
import asyncio, json, pathlib, subprocess, sys
import edge_tts
async def main(d):
    out = d / "mohan"; out.mkdir(exist_ok=True)
    takes = json.loads((d / "takes.json").read_text("utf-8")); files = []
    for k in sorted(takes):
        text, pace = takes[k][0], takes[k][1]
        rate = f"{round((pace - 1) * 100):+d}%"
        audio = b""
        async for c in edge_tts.Communicate(text, "te-IN-MohanNeural", rate=rate).stream():
            if c["type"] == "audio": audio += c["data"]
        mp3 = out / f"{k}.mp3"; mp3.write_bytes(audio)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp3), "-ar", "48000", "-ac", "1", "-sample_fmt", "s16", str(out / f"{k}.wav")], check=True)
        mp3.unlink(); files.append(f"{k}.wav")
    (out / "files.json").write_text(json.dumps(files))
asyncio.run(main(pathlib.Path(sys.argv[1])))

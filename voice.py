import asyncio, json, pathlib, sys
import edge_tts
VOICES = {"mohan": "te-IN-MohanNeural", "shruti": "te-IN-ShrutiNeural"}
async def main(d):
    for name, v in VOICES.items():
        out = d / name; out.mkdir(exist_ok=True)
        for i, text in enumerate(json.loads((d / "script.json").read_text("utf-8"))):
            words, audio = [], b""
            async for c in edge_tts.Communicate(text, v, rate="+4%", boundary="WordBoundary").stream():
                if c["type"] == "audio": audio += c["data"]
                else: words.append([c["offset"] / 1e7, c["duration"] / 1e7, c["text"]])
            (out / f"{i}.mp3").write_bytes(audio)
            (out / f"{i}.json").write_text(json.dumps(words, ensure_ascii=False), "utf-8")
asyncio.run(main(pathlib.Path(sys.argv[1])))

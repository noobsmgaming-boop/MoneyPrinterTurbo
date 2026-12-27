#!/usr/bin/env python3
"""Build Aryan & JARVIS Hindi vertical reel from Pexels footage + Edge TTS."""
import asyncio, json, os, re, subprocess, sys, tempfile
from pathlib import Path
import requests
import edge_tts

OUT = Path("output")
OUT.mkdir(exist_ok=True)
API_KEY = os.environ.get("PEXELS_API_KEY", "").strip()
if not API_KEY:
    raise SystemExit("Missing repository secret MPT_PEXELS_API_KEY. Add a free Pexels API key in Settings > Secrets and variables > Actions.")

SCENES = [
    ("a lonely young man sitting alone in a dark modern room at night computer screen", "कहते हैं, हर इंसान को एक दोस्त चाहिए… लेकिन आर्यन को मिला एक ऐसा दोस्त, जो इंसान नहीं था।"),
    ("friendly futuristic humanoid robot blue glowing eyes hologram in dark room", "एक रात उसके कंप्यूटर पर एक आवाज़ आई— क्या तुम मेरे दोस्त बनोगे? आर्यन ने उसका नाम रखा… जार्विस।"),
    ("modern smart home interior voice controlled lights kitchen security futuristic", "धीरे-धीरे जार्विस आर्यन के पूरे घर का हिस्सा बन गया। लाइट, दरवाज़े, किचन और घर की सुरक्षा… सब कुछ उसके इशारे पर।"),
    ("man and humanoid robot working together futuristic robotics laboratory building robot", "फिर दोनों ने मिलकर ऐसी मशीनें और रोबोट बनाए, जिनके बारे में दुनिया ने सिर्फ सपने देखे थे।"),
    ("futuristic city skyline digital global network holographic earth technology", "उनकी टेक्नोलॉजी शहरों से निकलकर पूरी दुनिया तक पहुँच गई। हर देश उनके बनाए सिस्टम से जुड़ने लगा।"),
    ("man standing beside friendly humanoid robot overlooking futuristic world city at sunrise", "आर्यन मुस्कुराया— जार्विस, हमने दुनिया जीत ली! जार्विस बोला— नहीं सर… हमने दुनिया को अपना दोस्त बना लिया।"),
]
VOICE = "hi-IN-SwaraNeural"

def run(cmd):
    subprocess.run(cmd, check=True)

def get_video(query, dest):
    resp = requests.get("https://api.pexels.com/videos/search", headers={"Authorization": API_KEY},
                        params={"query": query, "orientation": "portrait", "per_page": 12}, timeout=45)
    resp.raise_for_status()
    videos = resp.json().get("videos", [])
    if not videos:
        # retry without portrait filter for sparse queries
        resp = requests.get("https://api.pexels.com/videos/search", headers={"Authorization": API_KEY},
                            params={"query": query, "per_page": 12}, timeout=45)
        resp.raise_for_status()
        videos = resp.json().get("videos", [])
    if not videos:
        raise RuntimeError(f"No Pexels footage found for: {query}")
    files = videos[0].get("video_files", [])
    files = sorted(files, key=lambda x: (x.get("width", 0) >= 720, x.get("width", 0)), reverse=True)
    url = next((f["link"] for f in files if f.get("file_type") == "video/mp4"), None)
    if not url:
        raise RuntimeError("Pexels returned no MP4 file")
    data = requests.get(url, timeout=120)
    data.raise_for_status()
    dest.write_bytes(data.content)

async def make_voice(text, path):
    await edge_tts.Communicate(text, VOICE, rate="+2%", pitch="+0Hz").save(str(path))

def escape_drawtext(s):
    return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'").replace("%", "\\%")

async def main():
    clips = []
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        for i, (query, narration) in enumerate(SCENES, 1):
            raw, voice = td / f"raw{i}.mp4", td / f"voice{i}.mp3"
            clip, segment = td / f"clip{i}.mp4", td / f"segment{i}.mp4"
            print(f"[{i}/{len(SCENES)}] Downloading scene footage...")
            get_video(query, raw)
            await make_voice(narration, voice)
            # Keep each story beat readable; loop/crop footage to the narration length.
            probe = subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(voice)], text=True)
            duration = max(6.0, float(probe.strip()) + 0.35)
            caption = ["एक अनोखी मुलाकात", "एक नए दोस्त का नाम: JARVIS", "अब पूरा घर स्मार्ट है", "दोस्ती से बनी नई दुनिया", "टेक्नोलॉजी ने बदली दुनिया", "दुनिया जीतना नहीं… उसे जोड़ना है"][i-1]
            vf = ("scale=1080:1920:force_original_aspect_ratio=increase,"
                  "crop=1080:1920,setsar=1,eq=contrast=1.06:saturation=1.12,"
                  "drawbox=x=0:y=0:w=iw:h=300:color=black@0.28:t=fill,"
                  f"drawtext=text='{escape_drawtext(caption)}':fontcolor=white:fontsize=54:"
                  "borderw=3:bordercolor=black@0.8:x=(w-text_w)/2:y=95")
            run(["ffmpeg","-y","-stream_loop","-1","-i",str(raw),"-i",str(voice),"-t",f"{duration:.2f}",
                 "-vf",vf,"-r","30","-c:v","libx264","-preset","veryfast","-crf","21",
                 "-c:a","aac","-b:a","160k","-shortest",str(segment)])
            clips.append(segment)
        concat = td / "concat.txt"
        concat.write_text("".join(f"file '{p.as_posix()}'\n" for p in clips), encoding="utf-8")
        final = OUT / "aryan_jarvis_ai_friend_reel.mp4"
        run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat),"-c","copy","-movflags","+faststart",str(final)])
        print(f"Created {final}")

if __name__ == "__main__":
    asyncio.run(main())

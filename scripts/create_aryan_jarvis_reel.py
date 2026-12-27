#!/usr/bin/env python3
"""Create a Hindi 9:16 Aryan & JARVIS sci-fi reel without paid API keys."""
import asyncio, math, os, random, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import edge_tts

W, H, FPS = 1080, 1920, 30
OUT = Path("output")
OUT.mkdir(exist_ok=True)
VOICE = "hi-IN-SwaraNeural"
SCENES = [
 ("एक अकेली रात", "कहते हैं, हर इंसान को एक दोस्त चाहिए… लेकिन आर्यन को मिला एक ऐसा दोस्त, जो इंसान नहीं था।", "lonely"),
 ("मिला नया दोस्त: JARVIS", "एक रात उसके कंप्यूटर पर एक आवाज़ आई— क्या तुम मेरे दोस्त बनोगे? आर्यन ने उसका नाम रखा… जार्विस।", "meet"),
 ("अब पूरा घर स्मार्ट है", "धीरे-धीरे जार्विस आर्यन के पूरे घर का हिस्सा बन गया। लाइट, दरवाज़े, किचन और घर की सुरक्षा… सब कुछ उसके इशारे पर।", "home"),
 ("दोस्ती से बनी नई दुनिया", "फिर दोनों ने मिलकर ऐसी मशीनें और रोबोट बनाए, जिनके बारे में दुनिया ने सिर्फ सपने देखे थे।", "build"),
 ("टेक्नोलॉजी ने बदली दुनिया", "उनकी टेक्नोलॉजी शहरों से निकलकर पूरी दुनिया तक पहुँच गई। हर देश उनके बनाए सिस्टम से जुड़ने लगा।", "world"),
 ("दुनिया को अपना दोस्त बनाया", "आर्यन मुस्कुराया— जार्विस, हमने दुनिया जीत ली! जार्विस बोला— नहीं सर… हमने दुनिया को अपना दोस्त बना लिया।", "final"),
]
NARRATOR = Path("/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf")
BOLD = Path("/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf")

def run(cmd):
    subprocess.run(cmd, check=True)

def font(path, size):
    p = path if path.exists() else Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    return ImageFont.truetype(str(p), size)

def wrap(draw, text, fnt, maxw):
    words, lines, line = text.split(), [], ""
    for word in words:
        test = (line + " " + word).strip()
        if draw.textbbox((0,0), test, font=fnt)[2] <= maxw: line = test
        else:
            if line: lines.append(line)
            line = word
    if line: lines.append(line)
    return lines

def make_art(kind, title, index, path):
    random.seed(80 + index)
    im = Image.new("RGB", (W,H))
    px = im.load()
    for y in range(H):
        t=y/H
        c=(int(4+5*t),int(10+9*t),int(27+28*t))
        for x in range(W): px[x,y]=c
    glow=Image.new("RGBA",(W,H),(0,0,0,0)); gd=ImageDraw.Draw(glow)
    gd.ellipse((180,260,900,980),fill=(0,150,255,65))
    gd.ellipse((320,420,780,880),fill=(80,40,255,55))
    glow=glow.filter(ImageFilter.GaussianBlur(100)); im=Image.alpha_composite(im.convert("RGBA"),glow)
    d=ImageDraw.Draw(im,"RGBA")
    # starfield / digital particles
    for _ in range(190):
        x=random.randrange(W); y=random.randrange(H)
        r=random.choice([2,3,4]); d.ellipse((x-r,y-r,x+r,y+r),fill=(100,190,255,random.randrange(45,150)))
    # horizon grid
    for y in range(1180,1780,55): d.line((0,y,W,y),fill=(30,115,190,65),width=2)
    for x in range(-900,1900,130): d.line((540,1120,x,1780),fill=(30,115,190,55),width=2)
    # futuristic buildings for city/world/final
    if kind in ("world","final","build"):
        for x in range(-20,W,105):
            bh=random.randrange(220,720); top=1330-bh
            d.rounded_rectangle((x,top,x+78,1450),radius=9,fill=(8,25,52,235),outline=(40,150,220,180),width=3)
            for wy in range(top+28,1420,48):
                for wx in range(x+15,x+68,28): d.rectangle((wx,wy,wx+9,wy+17),fill=(70,190,255,180))
    # person silhouette
    def person(cx,cy,scale=1):
        d.ellipse((cx-48*scale,cy-210*scale,cx+48*scale,cy-114*scale),fill=(5,8,17,255),outline=(60,155,220,220),width=4)
        d.rounded_rectangle((cx-76*scale,cy-112*scale,cx+76*scale,cy+155*scale),radius=int(35*scale),fill=(5,9,20,255),outline=(55,135,210,220),width=4)
    # JARVIS robot
    def robot(cx,cy,scale=1):
        d.rounded_rectangle((cx-105*scale,cy-205*scale,cx+105*scale,cy+35*scale),radius=int(58*scale),fill=(25,43,66,255),outline=(90,205,255,255),width=6)
        d.rounded_rectangle((cx-75*scale,cy-145*scale,cx+75*scale,cy-48*scale),radius=int(35*scale),fill=(3,12,28,255),outline=(45,140,220,230),width=3)
        d.ellipse((cx-52*scale,cy-112*scale,cx-12*scale,cy-88*scale),fill=(40,220,255,255))
        d.ellipse((cx+12*scale,cy-112*scale,cx+52*scale,cy-88*scale),fill=(40,220,255,255))
        d.rounded_rectangle((cx-135*scale,cy+42*scale,cx+135*scale,cy+310*scale),radius=int(42*scale),fill=(19,34,55,255),outline=(75,165,230,240),width=5)
        d.line((cx-75*scale,cy+95*scale,cx+75*scale,cy+95*scale),fill=(30,210,255,220),width=5)
    if kind=="lonely":
        d.rounded_rectangle((570,610,965,1130),radius=25,fill=(8,25,48,255),outline=(55,160,240,255),width=7)
        d.rectangle((610,650,925,1060),fill=(2,8,20,255))
        for _ in range(24):
            x=random.randrange(630,900); y=random.randrange(670,1030)
            d.line((x,y,x+random.randrange(-50,50),y+random.randrange(15,65)),fill=(20,140,230,130),width=3)
        person(340,1280,1.4)
    elif kind=="meet":
        person(300,1330,1.1); robot(740,1200,1.25)
        d.ellipse((380,450,700,770),outline=(40,190,255,190),width=5)
        d.ellipse((420,490,660,730),outline=(40,190,255,110),width=3)
    elif kind=="home":
        d.polygon([(170,920),(540,610),(910,920)],fill=(10,35,65,255),outline=(70,180,245,255))
        d.rectangle((230,910,850,1450),fill=(9,26,49,255),outline=(65,160,230,255),width=6)
        for x in (320,500,680): d.rounded_rectangle((x,1030,x+105,1190),radius=8,fill=(35,140,220,150),outline=(90,210,255,255),width=4)
        d.rectangle((475,1230,610,1450),fill=(5,14,28,255),outline=(65,160,230,255),width=4)
        robot(820,1390,.58)
    elif kind=="build":
        person(300,1370,.95); robot(730,1260,.95)
        d.ellipse((390,430,700,740),outline=(30,195,255,210),width=8)
        for a in range(0,360,45):
            x=545+220*math.cos(math.radians(a)); y=585+220*math.sin(math.radians(a))
            d.line((545,585,x,y),fill=(45,180,255,150),width=4)
    elif kind=="world":
        d.ellipse((265,430,815,980),fill=(10,80,135,180),outline=(80,220,255,255),width=9)
        for a in range(0,360,30):
            x=540+270*math.cos(math.radians(a)); y=705+270*math.sin(math.radians(a))
            d.line((540,705,x,y),fill=(70,210,255,130),width=3)
        for _ in range(25):
            x=random.randrange(300,780); y=random.randrange(480,930)
            d.ellipse((x,y,x+12,y+12),fill=(110,230,255,230))
    else:
        person(365,1370,1.05); robot(720,1260,1.0)
        d.ellipse((90,350,990,1250),outline=(30,180,255,100),width=5)
        d.ellipse((150,410,930,1190),outline=(30,180,255,70),width=3)
    # title panel
    d.rounded_rectangle((55,95,1025,300),radius=34,fill=(2,10,24,210),outline=(60,175,245,170),width=3)
    tf=font(BOLD,58)
    lines=wrap(d,title,tf,890)
    yy=130
    for line in lines[:2]:
        bb=d.textbbox((0,0),line,font=tf); d.text(((W-(bb[2]-bb[0]))/2,yy),line,font=tf,fill=(240,250,255,255),stroke_width=2,stroke_fill=(0,20,50,255)); yy+=78
    d.rounded_rectangle((55,1570,1025,1845),radius=30,fill=(0,5,18,220),outline=(45,135,210,170),width=2)
    d.text((95,1605),"एक AI दोस्त की कहानी",font=font(BOLD,39),fill=(100,215,255,255))
    d.text((95,1680),"ARYAN  ×  JARVIS",font=font(BOLD,58),fill=(255,255,255,255))
    d.text((95,1770),"एक दोस्ती जिसने भविष्य बदल दिया",font=font(NARRATOR,34),fill=(190,220,245,255))
    im.convert("RGB").save(path,quality=94)

async def voice(text,path):
    await edge_tts.Communicate(text,VOICE,rate="+1%",pitch="-1Hz").save(str(path))

async def main():
    clips=[]
    with tempfile.TemporaryDirectory() as temp:
        td=Path(temp)
        for i,(title,narration,kind) in enumerate(SCENES,1):
            art,mp3,clip=td/f"art{i}.jpg",td/f"voice{i}.mp3",td/f"scene{i}.mp4"
            print(f"Creating cinematic scene {i}/{len(SCENES)}: {title}")
            make_art(kind,title,i,art)
            await voice(narration,mp3)
            dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(mp3)],text=True).strip())+0.7
            frames=max(1,int(dur*FPS))
            vf=f"zoompan=z='min(zoom+0.0007,1.08)':d={frames}:s={W}x{H}:fps={FPS},format=yuv420p"
            run(["ffmpeg","-y","-loop","1","-i",str(art),"-i",str(mp3),"-vf",vf,"-t",f"{dur:.2f}",
                 "-c:v","libx264","-preset","veryfast","-crf","20","-c:a","aac","-b:a","160k","-shortest",str(clip)])
            clips.append(clip)
        listing=td/"concat.txt"
        listing.write_text("".join(f"file '{p.as_posix()}'\n" for p in clips),encoding="utf-8")
        silent=td/"joined.mp4"
        run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(listing),"-c","copy",str(silent)])
        final=OUT/"aryan_jarvis_ai_friend_reel.mp4"
        # Generate a subtle original electronic ambient score; no copyrighted music used.
        run(["ffmpeg","-y","-i",str(silent),"-f","lavfi","-i","sine=frequency=55:sample_rate=44100",
             "-f","lavfi","-i","sine=frequency=82.41:sample_rate=44100",
             "-filter_complex","[1:a]volume=0.035,lowpass=f=180[a1];[2:a]volume=0.018,lowpass=f=240[a2];[a1][a2]amix=inputs=2:duration=longest,afade=t=in:st=0:d=2,afade=t=out:st=50:d=8[m];[0:a][m]amix=inputs=2:duration=first:dropout_transition=2[a]",
             "-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart",str(final)])
        print(f"SUCCESS: {final}")

if __name__=="__main__":
    asyncio.run(main())

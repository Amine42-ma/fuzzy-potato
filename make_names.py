# يولّد صوت كل اسم في names.txt عبر SpeechGen أثناء البناء على GitHub.
# المفاتيح من GitHub Secrets ولا تدخل في الـ APK.
import hashlib, json, os, pathlib, subprocess, sys, urllib.parse, urllib.request

FX = "highpass=f=90,acompressor=threshold=-18dB:ratio=3,aecho=0.8:0.85:55:0.18,loudnorm=I=-10:TP=-1"


def names():
    out = []
    for line in pathlib.Path("names.txt").read_text(encoding="utf-8-sig").split("\n"):
        n = line.replace("\ufeff", "").strip()
        if n and not n.startswith("#") and n not in out:
            out.append(n)
    return out


def get(url, data=None):
    req = urllib.request.Request(url, data=data, headers={"User-Agent": "nitro-nova-build"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def speak(text, voice, token, email):
    form = {"token": token, "email": email, "voice": voice, "text": text, "format": "mp3",
            "speed": "1.08", "pitch": "1", "sample_rate": "24000", "bitrate": "96", "channels": "1"}
    j = json.loads(get("https://speechgen.io/index.php?r=api/text", urllib.parse.urlencode(form).encode()))
    if str(j.get("status")) != "1" or not j.get("file"):
        sys.exit("::error::SpeechGen: %s" % j.get("error", j))
    return get(j["file"])


def main():
    token, email = os.environ.get("SPEECHGEN_TOKEN"), os.environ.get("SPEECHGEN_EMAIL")
    if not token or not email:
        print("::warning::SPEECHGEN_TOKEN / SPEECHGEN_EMAIL غير موجودين: الأسماء الجديدة ستكون بلا صوت")
        return
    voice = os.environ.get("VOICE") or "Jamal"
    cache = pathlib.Path(".namecache")
    cache.mkdir(exist_ok=True)
    for i, n in enumerate(names()):
        raw = cache / (hashlib.md5(f"{voice}|{n}".encode()).hexdigest() + ".mp3")
        if not raw.exists():
            raw.write_bytes(speak(n + "!", voice, token, email))
            print("new:", n)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af", FX,
                        "-ar", "44100", f"voice_name_{i}.mp3"], check=True)
    print("names ready:", len(names()))


if __name__ == "__main__":
    main()

from flask import Flask, request, render_template_string, send_file
import yt_dlp, os, uuid

app = Flask(__name__)
os.makedirs("downloads", exist_ok=True)

HTML = """
<!doctype html>
<html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pengunduh Video</title>
<link rel="manifest" href="/static/manifest.json">
<meta name="theme-color" content="#111111">
<link rel="apple-touch-icon" href="/static/icon-192.png">
</head>
<body style="font-family:sans-serif;max-width:600px;margin:40px auto;padding:20px">
<h2>Pengunduh Video</h2>
<form method="post">
<input name="url" placeholder="Tempel link video" style="width:100%;padding:14px;box-sizing:border-box" required>
<br><br>
<select name="format" style="padding:12px;width:100%">
<option value="mp4">MP4 - Video</option>
<option value="mp3">MP3 - Audio saja</option>
</select>
<br><br>
<button style="padding:14px;width:100%;background:#111;color:#fff;border:0;border-radius:8px">Unduh</button>
</form>
<button id="installBtn" style="display:none;padding:14px;width:100%;margin-top:12px;border-radius:8px">Install Aplikasi</button>
<p style="color:red">{{msg}}</p>
<script>
if ('serviceWorker' in navigator) navigator.serviceWorker.register('/static/sw.js');
let promptInstall;
window.addEventListener('beforeinstallprompt', e => {
  e.preventDefault(); promptInstall = e;
  document.getElementById('installBtn').style.display = 'block';
});
document.getElementById('installBtn').onclick = () => promptInstall.prompt();
</script>
</body></html>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        return render_template_string(HTML, msg="")
    url, fmt = request.form["url"], request.form["format"]
    name = str(uuid.uuid4())[:8]
    opts = {"outtmpl": f"downloads/{name}.%(ext)s", "quiet": True, "noplaylist": True}
    if fmt == "mp3":
        opts.update({"format": "bestaudio/best",
            "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3"}]})
    else:
        opts["format"] = "best[ext=mp4]/best"
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            if fmt == "mp3":
                filename = filename.rsplit(".", 1)[0] + ".mp3"
        return send_file(filename, as_attachment=True)
    except Exception as e:
        return render_template_string(HTML, msg=f"Gagal: {e}")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))

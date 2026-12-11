import os
import subprocess
import tempfile
from pathlib import Path
from flask import Flask, render_template, request, send_file, jsonify
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 500 * 1024 * 1024  # 500 MB

ALLOWED = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".mp3", ".wav", ".m4a", ".aac", ".flac"}
VIDEO_HEIGHTS = {"360p": 360, "480p": 480, "720p HD": 720, "1080p Full HD": 1080, "1440p 2K": 1440, "2160p 4K": 2160}

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/convert")
def convert():
    uploaded = request.files.get("media")
    kind = request.form.get("kind", "video")
    quality = request.form.get("quality", "720p HD")
    fmt = request.form.get("format", "mp4").lower()

    if not uploaded or not uploaded.filename:
        return jsonify(error="Pehle apni media file select karein."), 400

    original_name = secure_filename(uploaded.filename)
    suffix = Path(original_name).suffix.lower()
    if suffix not in ALLOWED:
        return jsonify(error="Yeh file type supported nahi hai."), 400
    if kind not in {"video", "audio"}:
        return jsonify(error="Invalid media type."), 400
    if kind == "video" and fmt not in {"mp4", "webm"}:
        return jsonify(error="Video ke liye MP4 ya WEBM chunein."), 400
    if kind == "audio" and fmt not in {"mp3", "wav"}:
        return jsonify(error="Audio ke liye MP3 ya WAV chunein."), 400

    with tempfile.TemporaryDirectory() as temp_dir:
        src = Path(temp_dir) / ("source" + suffix)
        out = Path(temp_dir) / ("yu_downloader." + fmt)
        uploaded.save(src)

        cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(src)]
        if kind == "video":
            if fmt == "mp4":
                height = VIDEO_HEIGHTS.get(quality, 720)
                cmd += ["-vf", f"scale=-2:min({height}\\,ih)", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-c:a", "aac", "-movflags", "+faststart"]
            else:
                height = VIDEO_HEIGHTS.get(quality, 720)
                cmd += ["-vf", f"scale=-2:min({height}\\,ih)", "-c:v", "libvpx-vp9", "-crf", "32", "-b:v", "0", "-c:a", "libopus"]
        else:
            if fmt == "mp3":
                cmd += ["-vn", "-c:a", "libmp3lame", "-b:a", quality if quality.endswith("kbps") else "192k"]
            else:
                cmd += ["-vn", "-c:a", "pcm_s16le"]
        cmd.append(str(out))

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
            if result.returncode != 0 or not out.exists():
                return jsonify(error="File convert nahi hui. Kripya doosri supported file try karein."), 422
            return send_file(out, as_attachment=True, download_name=f"YU_DOWNLOADER.{fmt}")
        except subprocess.TimeoutExpired:
            return jsonify(error="Conversion mein bahut samay laga. Chhoti file try karein."), 408

@app.errorhandler(413)
def too_large(_):
    return jsonify(error="File 500 MB se chhoti honi chahiye."), 413

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "10000")))

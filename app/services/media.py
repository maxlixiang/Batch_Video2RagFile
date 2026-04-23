import glob
import os
import shutil
import subprocess
import tempfile
from datetime import datetime

from app.utils.text import sanitize_filename


def download_video_logic(url, mode="video"):
    import yt_dlp

    download_dir = "downloads"
    os.makedirs(download_dir, exist_ok=True)
    ydl_opts = {
        "outtmpl": f"{download_dir}/%(title)s.%(ext)s",
        "quiet": True,
        "no_warnings": True,
        "restrictfilenames": False,
        "updatetime": False,
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    }
    if mode == "audio":
        ydl_opts.update({
            "format": "bestaudio/best",
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }],
        })
    else:
        ydl_opts.update({"format": "bestvideo+bestaudio/best"})

    if os.path.exists("cookies.txt"):
        ydl_opts["cookiefile"] = "cookies.txt"

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
            valid_extensions = ["*.mp4", "*.mkv", "*.webm", "*.mp3", "*.m4a", "*.wav"]
            downloaded_files = []
            for extension in valid_extensions:
                downloaded_files.extend(glob.glob(f"{download_dir}/{extension}"))
            if not downloaded_files:
                return {"status": "error", "msg": "下载未找到文件"}
            latest_file = max(downloaded_files, key=os.path.getmtime)
            return {
                "status": "success",
                "file_path": latest_file,
                "title": os.path.basename(latest_file),
                "thumbnail": None,
            }
    except Exception as error:
        return {"status": "error", "msg": str(error)}


def collect_media_files(folder_path):
    supported_extensions = ("*.mp4", "*.mkv", "*.webm", "*.mov", "*.avi", "*.mp3", "*.m4a", "*.wav")
    media_files = []
    for pattern in supported_extensions:
        media_files.extend(glob.glob(os.path.join(folder_path, pattern)))
    return sorted(media_files, key=os.path.getmtime)


def collect_video_files(folder_path):
    supported_extensions = ("*.mp4", "*.mkv", "*.webm", "*.mov", "*.avi")
    video_files = []
    for pattern in supported_extensions:
        video_files.extend(glob.glob(os.path.join(folder_path, pattern)))
    return sorted(video_files, key=os.path.getmtime)


def save_transcript_file(text, source_path, output_dir):
    base_name = os.path.splitext(os.path.basename(source_path))[0]
    date_prefix = datetime.now().strftime("%Y-%m-%d")
    safe_name = sanitize_filename(base_name)
    output_name = f"{date_prefix}+{safe_name}.txt"
    output_path = os.path.join(output_dir, output_name)

    duplicate_index = 1
    while os.path.exists(output_path):
        output_name = f"{date_prefix}+{safe_name}_{duplicate_index}.txt"
        output_path = os.path.join(output_dir, output_name)
        duplicate_index += 1

    with open(output_path, "w", encoding="utf-8") as file:
        file.write(text)

    return output_path


def persist_uploaded_files(uploaded_files, temp_folder_name, forced_suffix=None):
    temp_dir = os.path.join(tempfile.gettempdir(), temp_folder_name)
    os.makedirs(temp_dir, exist_ok=True)
    persisted_files = []

    for uploaded_file in uploaded_files:
        source_name = os.path.splitext(uploaded_file.name)[0]
        suffix = forced_suffix or os.path.splitext(uploaded_file.name)[1]
        safe_name = sanitize_filename(source_name) + suffix
        temp_path = os.path.join(temp_dir, safe_name)
        duplicate_index = 1

        while os.path.exists(temp_path):
            temp_path = os.path.join(temp_dir, f"{sanitize_filename(source_name)}_{duplicate_index}{suffix}")
            duplicate_index += 1

        with open(temp_path, "wb") as file:
            file.write(uploaded_file.getbuffer())

        persisted_files.append(temp_path)

    return persisted_files


def convert_video_to_mp3(video_path, output_dir):
    ffmpeg_path = shutil.which("ffmpeg")
    if not ffmpeg_path:
        raise RuntimeError("未检测到 ffmpeg，请先安装并加入系统 PATH。")

    base_name = sanitize_filename(os.path.splitext(os.path.basename(video_path))[0])
    output_path = os.path.join(output_dir, f"{base_name}.mp3")
    command = [
        ffmpeg_path,
        "-y",
        "-i", video_path,
        "-vn",
        "-acodec", "libmp3lame",
        "-q:a", "2",
        output_path,
    ]

    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        error_msg = result.stderr.strip() or result.stdout.strip() or "ffmpeg 转换失败"
        raise RuntimeError(error_msg)
    return output_path

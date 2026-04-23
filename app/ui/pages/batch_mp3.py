import os

import streamlit as st

from app.services.media import collect_video_files, convert_video_to_mp3, persist_uploaded_files
from app.ui.components import show_result_paths


def render():
    st.markdown("#### 🎵 批量视频转MP3")
    st.caption("支持扫描本地目录，或直接选择多个视频文件；程序会逐个提取音频并生成同名 mp3 文件。")

    default_video_input_dir = st.session_state.get("current_mp3_input_dir", os.path.abspath("downloads"))
    default_mp3_output_dir = st.session_state.get("current_mp3_output_dir", "")

    mp3_input_dir = st.text_input("视频目录", value=default_video_input_dir, placeholder=r"输入本地目录，例如 F:\Videos", key="mp3_input_dir_text")
    mp3_output_dir = st.text_input("MP3输出目录", value=default_mp3_output_dir, placeholder="留空则保存到源视频目录", key="mp3_output_dir_text")
    uploaded_mp3_files = st.file_uploader(
        "直接选择多个视频文件",
        type=["mp4", "mkv", "webm", "mov", "avi"],
        accept_multiple_files=True,
        key="mp3_file_uploader",
    )

    st.info("每个视频生成一个同名 mp3 文件，例如 `示例视频.mp4 -> 示例视频.mp3`")
    scan_mp3_btn = st.button("扫描视频文件", use_container_width=True, key="scan_mp3_btn")
    start_mp3_btn = st.button("开始批量转MP3", type="primary", use_container_width=True, key="start_mp3_btn")

    if scan_mp3_btn:
        st.session_state.current_mp3_input_dir = mp3_input_dir
        st.session_state.current_mp3_output_dir = mp3_output_dir
        if not mp3_input_dir or not os.path.isdir(mp3_input_dir):
            st.session_state.batch_video_files = []
            st.error("请输入有效的视频目录。")
        else:
            st.session_state.batch_video_files = collect_video_files(mp3_input_dir)

    video_files = _discover_video_files(mp3_input_dir)
    uploaded_video_count = len(uploaded_mp3_files) if uploaded_mp3_files else 0

    if uploaded_video_count:
        st.success(f"已选择 {uploaded_video_count} 个视频文件。")
        with st.expander("查看已选择视频", expanded=False):
            for uploaded_file in uploaded_mp3_files:
                st.write(uploaded_file.name)

    if video_files:
        st.success(f"找到 {len(video_files)} 个可转换视频。")
        with st.expander("查看待转换视频", expanded=False):
            for video_file in video_files:
                st.write(video_file)
    elif mp3_input_dir and not uploaded_video_count:
        st.warning("当前目录下未找到支持的视频文件。")

    if start_mp3_btn:
        _run_batch_mp3(mp3_input_dir, mp3_output_dir, uploaded_mp3_files)


def _discover_video_files(mp3_input_dir):
    video_files = st.session_state.get("batch_video_files", [])
    if mp3_input_dir and os.path.isdir(mp3_input_dir) and not video_files:
        video_files = collect_video_files(mp3_input_dir)
        st.session_state.batch_video_files = video_files
    return video_files


def _run_batch_mp3(mp3_input_dir, mp3_output_dir, uploaded_mp3_files):
    st.session_state.current_mp3_input_dir = mp3_input_dir
    st.session_state.current_mp3_output_dir = mp3_output_dir

    if uploaded_mp3_files:
        output_dir = mp3_output_dir.strip() or os.path.abspath("batch_mp3_outputs")
        os.makedirs(output_dir, exist_ok=True)
        video_files = persist_uploaded_files(uploaded_mp3_files, "batch_video2mp3_uploads")
    elif not mp3_input_dir or not os.path.isdir(mp3_input_dir):
        st.error("请输入有效的视频目录，或直接选择多个视频文件。")
        return
    else:
        output_dir = mp3_output_dir.strip() or mp3_input_dir
        os.makedirs(output_dir, exist_ok=True)
        video_files = collect_video_files(mp3_input_dir)
        st.session_state.batch_video_files = video_files

    if not video_files:
        st.warning("没有可转换的视频文件。")
        return

    progress_bar = st.progress(0.0)
    status_placeholder = st.empty()
    result_placeholder = st.container()
    success_files = []
    failed_files = []

    for index, video_file in enumerate(video_files, start=1):
        status_placeholder.info(f"正在转换 {index}/{len(video_files)}: {os.path.basename(video_file)}")
        try:
            saved_path = convert_video_to_mp3(video_file, output_dir)
            success_files.append(saved_path)
            with result_placeholder:
                st.success(f"已完成: `{os.path.basename(video_file)}` -> `{saved_path}`")
        except Exception as error:
            failed_files.append((video_file, str(error)))
            with result_placeholder:
                st.error(f"转换失败: `{os.path.basename(video_file)}` - {error}")
        progress_bar.progress(index / len(video_files))

    status_placeholder.success(f"批量转MP3完成。成功 {len(success_files)} 个，失败 {len(failed_files)} 个。")
    if success_files:
        show_result_paths("已生成MP3", success_files)
    if failed_files:
        st.markdown("##### 失败文件")
        for video_file, error_msg in failed_files:
            st.write(f"{os.path.basename(video_file)}: {error_msg}")

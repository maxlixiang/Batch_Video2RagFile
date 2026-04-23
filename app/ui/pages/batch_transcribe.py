import os

import streamlit as st

from app.models import SidebarState
from app.services.media import collect_media_files, persist_uploaded_files, save_transcript_file
from app.services.transcription import transcribe_media
from app.ui.components import show_result_paths


def render(settings: SidebarState):
    st.markdown("#### 📄 批量视频转文字")
    st.caption("支持扫描本地目录，或直接选择多个 mp4 文件；程序会调用本地 SenseVoice 模型串行转录，并为每个文件保存独立 txt 文字稿。")

    default_input_dir = st.session_state.get("current_batch_input_dir", os.path.abspath("downloads"))
    default_output_dir = st.session_state.get("current_batch_output_dir", "")

    batch_input_dir = st.text_input("视频目录", value=default_input_dir, placeholder=r"输入本地目录，例如 F:\Videos")
    batch_output_dir = st.text_input("文字稿输出目录", value=default_output_dir, placeholder="留空则保存到源视频目录")
    uploaded_batch_files = st.file_uploader("直接选择多个 mp4 文件", type=["mp4"], accept_multiple_files=True)

    st.info("输出文件名格式：`YYYY-MM-DD+标题.txt`")
    scan_btn = st.button("扫描文件", use_container_width=True)
    start_batch_btn = st.button("开始批量转写", type="primary", use_container_width=True)

    if scan_btn:
        st.session_state.current_batch_input_dir = batch_input_dir
        st.session_state.current_batch_output_dir = batch_output_dir
        if not batch_input_dir or not os.path.isdir(batch_input_dir):
            st.session_state.batch_media_files = []
            st.error("请输入有效的视频目录。")
        else:
            st.session_state.batch_media_files = collect_media_files(batch_input_dir)

    media_files = _discover_media_files(batch_input_dir)
    uploaded_file_count = len(uploaded_batch_files) if uploaded_batch_files else 0

    if uploaded_file_count:
        st.success(f"已选择 {uploaded_file_count} 个 mp4 文件。")
        with st.expander("查看已选择文件", expanded=False):
            for uploaded_file in uploaded_batch_files:
                st.write(uploaded_file.name)

    if media_files:
        st.success(f"找到 {len(media_files)} 个可处理文件。")
        with st.expander("查看待处理文件", expanded=False):
            for media_file in media_files:
                st.write(media_file)
    elif batch_input_dir and not uploaded_file_count:
        st.warning("当前目录下未找到支持的视频或音频文件。")

    if start_batch_btn:
        _run_batch_transcription(settings, batch_input_dir, batch_output_dir, uploaded_batch_files)


def _discover_media_files(batch_input_dir):
    media_files = st.session_state.get("batch_media_files", [])
    if batch_input_dir and os.path.isdir(batch_input_dir) and not media_files:
        media_files = collect_media_files(batch_input_dir)
        st.session_state.batch_media_files = media_files
    return media_files


def _run_batch_transcription(settings, batch_input_dir, batch_output_dir, uploaded_batch_files):
    st.session_state.current_batch_input_dir = batch_input_dir
    st.session_state.current_batch_output_dir = batch_output_dir

    if uploaded_batch_files:
        output_dir = batch_output_dir.strip() or os.path.abspath("batch_transcripts")
        os.makedirs(output_dir, exist_ok=True)
        media_files = persist_uploaded_files(uploaded_batch_files, "batch_video2rag_uploads", forced_suffix=".mp4")
    elif not batch_input_dir or not os.path.isdir(batch_input_dir):
        st.error("请输入有效的视频目录，或直接选择多个 mp4 文件。")
        return
    else:
        output_dir = batch_output_dir.strip() or batch_input_dir
        os.makedirs(output_dir, exist_ok=True)
        media_files = collect_media_files(batch_input_dir)
        st.session_state.batch_media_files = media_files

    if not media_files:
        st.warning("没有可处理的文件。")
        return

    progress_bar = st.progress(0.0)
    status_placeholder = st.empty()
    result_placeholder = st.container()
    success_files = []
    failed_files = []

    for index, media_file in enumerate(media_files, start=1):
        status_placeholder.info(f"正在处理 {index}/{len(media_files)}: {os.path.basename(media_file)}")
        try:
            text_result = transcribe_media(media_file, settings.sensevoice_model)
            saved_path = save_transcript_file(text_result, media_file, output_dir)
            success_files.append(saved_path)
            with result_placeholder:
                st.success(f"已完成: `{os.path.basename(media_file)}` -> `{saved_path}`")
        except Exception as error:
            failed_files.append((media_file, str(error)))
            with result_placeholder:
                st.error(f"处理失败: `{os.path.basename(media_file)}` - {error}")
        progress_bar.progress(index / len(media_files))

    status_placeholder.success(f"批量转写完成。成功 {len(success_files)} 个，失败 {len(failed_files)} 个。")
    if success_files:
        show_result_paths("已生成文字稿", success_files)
    if failed_files:
        _show_failed_files(failed_files)


def _show_failed_files(failed_files):
    st.markdown("##### 失败文件")
    for media_file, error_msg in failed_files:
        st.write(f"{os.path.basename(media_file)}: {error_msg}")

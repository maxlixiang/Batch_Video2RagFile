import os

import streamlit as st

from app.models import SidebarState
from app.services.media import download_video_logic
from app.services.transcription import transcribe_media
from app.utils.text import extract_url


def render(settings: SidebarState):
    st.markdown("#### 🔗 视频链接解析")
    url_input = st.text_area("Input URL", height=100, placeholder="在此粘贴 B站/抖音/Youtube 链接...", label_visibility="collapsed")
    col_dl_1, _ = st.columns([1, 4])

    dl_btn_label = "⬇️ 下载视频" if "视频" in settings.download_format else "⬇️ 下载音频 (MP3)"
    with col_dl_1:
        analyze_btn = st.button(dl_btn_label, type="primary", use_container_width=True)
    st.markdown("---")

    if "current_video_path" not in st.session_state:
        st.session_state.current_video_path = None

    if analyze_btn and url_input:
        real_url = extract_url(url_input)
        if not real_url:
            st.error("❌ 未能在文本中找到有效的 http 链接")
        else:
            mode_code = "audio" if "MP3" in settings.download_format else "video"
            with st.status(f"正在下载{'音频' if mode_code == 'audio' else '视频'}...", expanded=True) as status:
                st.write(f"🔗 解析链接: `{real_url}`")
                result = download_video_logic(real_url, mode=mode_code)
                if result["status"] == "success":
                    status.update(label="✅ 下载成功！", state="complete", expanded=False)
                    st.session_state.current_video_path = result["file_path"]
                    st.session_state.current_video_title = result["title"]
                    st.rerun()
                else:
                    status.update(label="❌ 下载失败", state="error")
                    st.error(result["msg"])

    if st.session_state.current_video_path and os.path.exists(st.session_state.current_video_path):
        _render_preview_and_transcribe(settings)


def _render_preview_and_transcribe(settings: SidebarState):
    st.success(f"📂 文件已就绪: `{st.session_state.current_video_path}`")
    col_v_1, col_v_2 = st.columns([1, 1])
    with col_v_1:
        st.markdown("#### 📺 文件预览")
        if st.session_state.current_video_path.endswith(".mp4"):
            st.video(st.session_state.current_video_path)
        else:
            st.audio(st.session_state.current_video_path)

    with col_v_2:
        st.markdown("#### 📝 语音转录 (SenseVoice)")
        transcribe_btn = st.button("🎙️ 开始转录为文字", type="primary", use_container_width=True)
        if not transcribe_btn:
            return

        with st.status("SenseVoice 模型正在运行中...", expanded=True) as status:
            try:
                text_result = transcribe_media(st.session_state.current_video_path, settings.sensevoice_model)
                status.update(label="✅ 转录完成！", state="complete", expanded=False)
                st.text_area("转录结果", value=text_result, height=300)
                st.session_state.last_transcription = text_result
                st.info("💡 提示：转录内容已保存。")
            except Exception as error:
                status.update(label="❌ 转录失败", state="error")
                st.error(f"SenseVoice 错误: {error}")

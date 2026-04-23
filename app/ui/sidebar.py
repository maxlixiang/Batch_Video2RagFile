import streamlit as st

from app.constants import (
    APP_MODES,
    DEFAULT_SENSEVOICE_MODEL,
    PROMPT_MAP,
    TEMP_MAP,
    TEXT_POLISH_MODE,
    VIDEO_DOWNLOAD_MODE,
)
from app.models import SidebarState
from app.services.runtime import get_device_status


def render_sidebar():
    with st.sidebar:
        st.markdown("## 🌊 DeepFlow v8.3")
        st.caption("Visual Chunking Edition")
        st.markdown("---")

        _, device_msg = get_device_status()
        if "GPU" in device_msg:
            st.success(device_msg)
        else:
            st.warning(device_msg)
        st.markdown("---")

        app_mode = st.radio("Navigation", APP_MODES, index=0)
        st.markdown("---")

        if app_mode == TEXT_POLISH_MODE:
            return _render_text_sidebar(app_mode)
        return _render_media_sidebar(app_mode)


def _render_text_sidebar(app_mode):
    st.markdown("#### 🔑 API设置")
    api_key = st.text_input("API Key", type="password")
    base_url = st.text_input("Base URL", value="https://api.deepseek.com")
    model_name = st.selectbox("Model", ["deepseek-chat", "deepseek-coder"], index=0)

    st.markdown("---")
    st.markdown("#### 🛠️ 任务预设")

    if "user_system_prompt" not in st.session_state:
        st.session_state.user_system_prompt = PROMPT_MAP["录音稿深度整理 (Deep Clean)"]
    if "user_temperature" not in st.session_state:
        st.session_state.user_temperature = TEMP_MAP["录音稿深度整理 (Deep Clean)"]

    def on_preset_change():
        selected = st.session_state.preset_selector
        st.session_state.user_system_prompt = PROMPT_MAP[selected]
        st.session_state.user_temperature = TEMP_MAP[selected]

    st.selectbox("选择预设", list(PROMPT_MAP.keys()), key="preset_selector", on_change=on_preset_change)
    temperature = st.slider("创意温度", 0.0, 1.5, key="user_temperature", step=0.1)

    st.markdown("---")
    st.markdown("#### 📏 长文优化")
    enable_chunking = st.checkbox("启用分段处理 (Chunking)", value=True)
    chunk_size = st.number_input("分段字符数", min_value=500, max_value=4000, value=1500, step=100)

    return SidebarState(
        app_mode=app_mode,
        api_key=api_key,
        base_url=base_url,
        model_name=model_name,
        system_prompt=st.session_state.user_system_prompt,
        temperature=temperature,
        enable_chunking=enable_chunking,
        chunk_size=chunk_size,
    )


def _render_media_sidebar(app_mode):
    st.markdown("#### ⚙️ SenseVoice 设置")
    sensevoice_model = st.text_input("模型标识", value=DEFAULT_SENSEVOICE_MODEL)
    download_format = None
    if app_mode == VIDEO_DOWNLOAD_MODE:
        st.markdown("#### 📥 下载设置")
        download_format = st.radio("文件格式", ["视频 (MP4)", "纯音频 (MP3)"], index=0)

    return SidebarState(
        app_mode=app_mode,
        sensevoice_model=sensevoice_model,
        download_format=download_format,
    )

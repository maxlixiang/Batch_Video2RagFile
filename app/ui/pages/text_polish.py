import streamlit as st
from openai import OpenAI

from app.models import SidebarState
from app.ui.components import render_chunk_visualizer
from app.utils.text import smart_split_text


def render(settings: SidebarState):
    st.markdown(
        """
        <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 5px;">
            <span style="font-size: 1.4rem;">🧠</span>
            <h4 style="margin: 0; padding: 0;">系统指令控制 (System Prompt)</h4>
        </div>
        """,
        unsafe_allow_html=True,
    )
    system_prompt_input = st.text_area("System Prompt", height=100, key="user_system_prompt", label_visibility="collapsed")

    st.markdown("---")
    col_in, col_out = st.columns([1, 1])
    with col_in:
        user_input_temp = st.session_state.get("user_input_temp", "")
        count_str = f"{len(user_input_temp)} 字" if user_input_temp else "0 字"
        st.markdown(
            f"""
            <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 5px;">
                <h4 style="margin: 0;">📄 原始文本</h4>
                <span style='font-size:0.9em;color:#6c757d; font-family: monospace;'>{count_str}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        user_input = st.text_area("Input", height=500, label_visibility="collapsed", placeholder="输入文本...", key="user_input_temp")

        if st.session_state.get("last_transcription"):
            if st.button("📥 填入刚刚转录的文本"):
                st.info("请复制下方代码块内容到输入框 (Streamlit 安全限制无法直接写入)")
                st.code(st.session_state.last_transcription, language=None)

        start_btn = st.button("🚀 启动处理任务", type="primary", use_container_width=True)

    with col_out:
        st.markdown("#### 🤖 DeepSeek 响应")
        result_container = st.container(border=True, height=500)

        if not start_btn:
            return
        if not settings.api_key:
            st.error("请配置 API Key")
            return
        if not user_input:
            st.warning("请输入内容")
            return

        client = OpenAI(api_key=settings.api_key, base_url=settings.base_url)
        if not settings.enable_chunking or len(user_input) < settings.chunk_size:
            _render_single_response(client, settings, system_prompt_input, user_input, result_container)
            return
        _render_chunked_response(client, settings, system_prompt_input, user_input, result_container)


def _render_single_response(client, settings, system_prompt_input, user_input, result_container):
    with st.spinner("思考中..."):
        with result_container:
            try:
                stream = client.chat.completions.create(
                    model=settings.model_name,
                    messages=[
                        {"role": "system", "content": system_prompt_input},
                        {"role": "user", "content": user_input},
                    ],
                    temperature=settings.temperature,
                    stream=True,
                )
                st.write_stream(stream)
            except Exception as error:
                st.error(f"Error: {error}")


def _render_chunked_response(client, settings, system_prompt_input, user_input, result_container):
    chunks = smart_split_text(user_input, max_chars=settings.chunk_size)
    total_chunks = len(chunks)
    full_response_text = ""

    with result_container:
        vis_placeholder = st.empty()
        render_chunk_visualizer(total_chunks, -1, vis_placeholder)

        for idx, chunk in enumerate(chunks):
            render_chunk_visualizer(total_chunks, idx, vis_placeholder)
            st.caption(f"📝 正在处理: Part {idx + 1} / {total_chunks}")
            try:
                stream = client.chat.completions.create(
                    model=settings.model_name,
                    messages=[
                        {"role": "system", "content": system_prompt_input},
                        {"role": "user", "content": chunk},
                    ],
                    temperature=settings.temperature,
                    stream=True,
                )
                chunk_resp = st.write_stream(stream)
                full_response_text += chunk_resp + "\n\n"
                st.markdown("---")
            except Exception as error:
                st.error(f"Error in chunk {idx + 1}: {error}")
                break

        render_chunk_visualizer(total_chunks, total_chunks, vis_placeholder)

    with st.expander("📥 获取完整合并文本", expanded=True):
        st.text_area("Full Result", value=full_response_text, height=200)
        st.success(f"✅ 处理完成！共 {len(full_response_text)} 字")

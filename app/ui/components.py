import streamlit as st


def render_chunk_visualizer(total, current_processing_index, container):
    html_content = '<div class="chunk-container">'
    for index in range(total):
        display_num = index + 1
        if index < current_processing_index:
            state_class = "chunk-done"
        elif index == current_processing_index:
            state_class = "chunk-active"
        else:
            state_class = "chunk-pending"
        html_content += f'<div class="chunk-box {state_class}">{display_num}</div>'
    html_content += "</div>"
    container.markdown(html_content, unsafe_allow_html=True)


def show_result_paths(title, paths):
    st.markdown(f"##### {title}")
    for path in paths:
        st.write(path)

import streamlit as st


@st.cache_resource
def get_device_status():
    import torch

    if torch.cuda.is_available():
        gpu_name = torch.cuda.get_device_name(0)
        return "cuda:0", f"✅ GPU ({gpu_name})"
    return "cpu", "⚠️ CPU (Slow)"

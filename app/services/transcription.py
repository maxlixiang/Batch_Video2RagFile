import streamlit as st

from app.constants import DEFAULT_SENSEVOICE_MODEL
from app.services.runtime import get_device_status


@st.cache_resource
def load_sensevoice_model(model_name=DEFAULT_SENSEVOICE_MODEL):
    from funasr import AutoModel

    device, _ = get_device_status()
    try:
        return AutoModel(
            model=model_name,
            vad_model="fsmn-vad",
            vad_kwargs={"max_single_segment_time": 30000},
            device=device,
            trust_remote_code=True,
        )
    except Exception:
        return AutoModel(
            model=model_name,
            vad_model="fsmn-vad",
            vad_kwargs={"max_single_segment_time": 30000},
            device="cpu",
            trust_remote_code=True,
        )


def transcribe_media(file_path, model_name=DEFAULT_SENSEVOICE_MODEL):
    import zhconv
    from funasr.utils.postprocess_utils import rich_transcription_postprocess

    model = load_sensevoice_model(model_name)
    result = model.generate(
        input=file_path,
        cache={},
        language="auto",
        use_itn=True,
        batch_size_s=60,
        merge_vad=True,
        merge_length_s=15,
    )

    if not result:
        return ""

    first_result = result[0]
    raw_text = first_result.get("text", "") if isinstance(first_result, dict) else str(first_result)
    formatted_text = rich_transcription_postprocess(raw_text) if raw_text else ""
    return zhconv.convert(formatted_text, "zh-cn")

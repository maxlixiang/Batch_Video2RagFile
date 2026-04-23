from app.config import apply_global_styles, bootstrap_environment, configure_page
from app.constants import BATCH_MP3_MODE, BATCH_TRANSCRIBE_MODE, TEXT_POLISH_MODE, VIDEO_DOWNLOAD_MODE
from app.ui.pages import batch_mp3, batch_transcribe, text_polish, video_download
from app.ui.sidebar import render_sidebar


def run_app():
    bootstrap_environment()
    configure_page()
    apply_global_styles()

    settings = render_sidebar()
    if settings.app_mode == TEXT_POLISH_MODE:
        text_polish.render(settings)
    elif settings.app_mode == VIDEO_DOWNLOAD_MODE:
        video_download.render(settings)
    elif settings.app_mode == BATCH_TRANSCRIBE_MODE:
        batch_transcribe.render(settings)
    elif settings.app_mode == BATCH_MP3_MODE:
        batch_mp3.render()

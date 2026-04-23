from dataclasses import dataclass
from typing import Optional


@dataclass
class SidebarState:
    app_mode: str
    api_key: str = ""
    base_url: str = "https://api.deepseek.com"
    model_name: str = "deepseek-chat"
    system_prompt: str = ""
    temperature: float = 0.1
    enable_chunking: bool = True
    chunk_size: int = 1500
    sensevoice_model: str = ""
    download_format: Optional[str] = None

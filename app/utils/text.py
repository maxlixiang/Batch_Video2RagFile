import re


def extract_url(text: str):
    match = re.search(r"(https?://\S+)", text)
    return match.group(1) if match else None


def smart_split_text(text: str, max_chars: int = 1200):
    if not text:
        return []

    paragraphs = text.split("\n")
    chunks = []
    current_chunk = ""
    for paragraph in paragraphs:
        if len(current_chunk) + len(paragraph) < max_chars:
            current_chunk += paragraph + "\n"
            continue

        if current_chunk:
            chunks.append(current_chunk)
            current_chunk = ""

        if len(paragraph) > max_chars:
            for index in range(0, len(paragraph), max_chars):
                chunks.append(paragraph[index:index + max_chars])
        else:
            current_chunk = paragraph + "\n"

    if current_chunk:
        chunks.append(current_chunk)

    return chunks


def sanitize_filename(filename: str):
    sanitized = re.sub(r'[<>:"/\\|?*]+', "_", filename).strip()
    sanitized = re.sub(r"\s+", " ", sanitized)
    return sanitized.rstrip(". ") or "untitled"

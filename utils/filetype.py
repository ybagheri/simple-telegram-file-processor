from typing import Tuple
from core.constants import FileType

MIME_TYPE_MAP = {
    "video/mp4": FileType.VIDEO,
    "video/x-matroska": FileType.VIDEO,
    "video/x-msvideo": FileType.VIDEO,
    "video/quicktime": FileType.VIDEO,
    "video/webm": FileType.VIDEO,
    "video/mpeg": FileType.VIDEO,
    
    "audio/mpeg": FileType.AUDIO,
    "audio/mp4": FileType.AUDIO,
    "audio/ogg": FileType.AUDIO,
    "audio/wav": FileType.AUDIO,
    "audio/flac": FileType.AUDIO,
    "audio/aac": FileType.AUDIO,
    
    "application/pdf": FileType.PDF,
    
    "application/zip": FileType.ARCHIVE,
    "application/x-rar-compressed": FileType.ARCHIVE,
    "application/x-7z-compressed": FileType.ARCHIVE,
    "application/x-tar": FileType.ARCHIVE,
    "application/gzip": FileType.ARCHIVE,
    
    "image/jpeg": FileType.IMAGE,
    "image/png": FileType.IMAGE,
    "image/gif": FileType.IMAGE,
    "image/webp": FileType.IMAGE,
}

EXTENSION_MAP = {
    ".mp4": FileType.VIDEO,
    ".mkv": FileType.VIDEO,
    ".avi": FileType.VIDEO,
    ".mov": FileType.VIDEO,
    ".webm": FileType.VIDEO,
    ".mpg": FileType.VIDEO,
    ".mpeg": FileType.VIDEO,
    
    ".mp3": FileType.AUDIO,
    ".m4a": FileType.AUDIO,
    ".ogg": FileType.AUDIO,
    ".wav": FileType.AUDIO,
    ".flac": FileType.AUDIO,
    ".aac": FileType.AUDIO,
    
    ".pdf": FileType.PDF,
    
    ".zip": FileType.ARCHIVE,
    ".rar": FileType.ARCHIVE,
    ".7z": FileType.ARCHIVE,
    ".tar": FileType.ARCHIVE,
    ".gz": FileType.ARCHIVE,
    
    ".jpg": FileType.IMAGE,
    ".jpeg": FileType.IMAGE,
    ".png": FileType.IMAGE,
    ".gif": FileType.IMAGE,
    ".webp": FileType.IMAGE,
}

def detect_file_type(mime_type: str, extension: str) -> str:
    file_type = MIME_TYPE_MAP.get(mime_type)
    if file_type:
        return file_type
    
    file_type = EXTENSION_MAP.get(extension.lower())
    if file_type:
        return file_type
    
    return FileType.UNKNOWN

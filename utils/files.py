import shutil
from pathlib import Path
from typing import Optional
from core.logger import get_logger

logger = get_logger(__name__)

def safe_move(src: Path, dst: Path) -> bool:
    try:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dst))
        logger.info(f"Moved: {src} -> {dst}")
        return True
    except Exception as e:
        logger.error(f"Move failed: {src} -> {dst}, Error: {e}")
        return False

def safe_copy(src: Path, dst: Path) -> bool:
    try:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(str(src), str(dst))
        logger.info(f"Copied: {src} -> {dst}")
        return True
    except Exception as e:
        logger.error(f"Copy failed: {src} -> {dst}, Error: {e}")
        return False

def get_file_size_mb(file_path: Path) -> float:
    return file_path.stat().st_size / (1024 * 1024)

def ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path

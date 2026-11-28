import shutil
import uuid
from pathlib import Path
from config import TEMP_ROOT, MAX_FILE_SIZE_BYTES

def validate_extension(filename: str, allowed: set[str]) -> bool:
    return Path(filename).suffix.lower() in allowed

def check_file_size(file_size: int | None) -> bool:
    if file_size is None:
        return False
    return file_size <= MAX_FILE_SIZE_BYTES

def create_user_temp_dir(user_id: int) -> Path:
    """Each user gets an isolated temp directory per session."""
    session_dir = TEMP_ROOT / f"{user_id}_{uuid.uuid4().hex}"
    session_dir.mkdir(parents=True, exist_ok=True)
    return session_dir

def safe_cleanup(session_dir: Path) -> None:
    """Delete the entire session directory, ignore errors."""
    if session_dir and session_dir.exists():
        shutil.rmtree(session_dir, ignore_errors=True)

def original_stem(filename: str) -> str:
    """Get original filename without extension, fallback to 'file'."""
    stem = Path(filename).stem
    return stem if stem else "file"

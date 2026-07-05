import uuid
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from pathlib import Path
from core.constants import FileType, JobStatus
from config import PATHS, JOB_FOLDERS

@dataclass
class Job:
    user_id: int
    message_id: int
    file_type: str
    options: Dict[str, Any] = field(default_factory=dict)
    
    job_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    status: str = JobStatus.PENDING
    password: Optional[str] = None
    
    input_file: Optional[Path] = None
    output_files: List[Path] = field(default_factory=list)
    
    def __post_init__(self):
        self.base_dir = PATHS["downloads"] / f"job_{self.job_id}"
        self._create_folders()
    
    def _create_folders(self):
        for folder in JOB_FOLDERS:
            (self.base_dir / folder).mkdir(parents=True, exist_ok=True)
    
    @property
    def input_dir(self) -> Path:
        return self.base_dir / "input"
    
    @property
    def extracted_dir(self) -> Path:
        return self.base_dir / "extracted"
    
    @property
    def output_dir(self) -> Path:
        return self.base_dir / "output"
    
    @property
    def temp_dir(self) -> Path:
        return self.base_dir / "temp"
    
    @property
    def thumbs_dir(self) -> Path:
        return self.base_dir / "thumbs"
    
    def cleanup(self):
        import shutil
        if self.base_dir.exists():
            shutil.rmtree(self.base_dir)

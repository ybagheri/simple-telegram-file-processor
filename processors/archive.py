import py7zr
import rarfile
import zipfile
import tarfile
from pathlib import Path
from typing import Optional
from core.job import Job
from core.logger import get_logger

logger = get_logger(__name__)

class ArchiveProcessor:
    def __init__(self):
        self._password_callback = None
    
    def set_password_callback(self, callback):
        self._password_callback = callback
    
    async def process(self, job: Job) -> bool:
        logger.info(f"ArchiveProcessor processing: {job.job_id}")
        
        input_path = job.input_file
        if not input_path or not input_path.exists():
            logger.error(f"Input file not found: {input_path}")
            return False
        
        suffix = input_path.suffix.lower()
        
        try:
            if suffix == ".zip":
                return await self._extract_zip(input_path, job)
            elif suffix == ".rar":
                return await self._extract_rar(input_path, job)
            elif suffix in [".7z", ".7zip"]:
                return await self._extract_7z(input_path, job)
            elif suffix in [".tar", ".gz", ".bz2", ".xz"]:
                return await self._extract_tar(input_path, job)
            else:
                logger.error(f"Unsupported archive format: {suffix}")
                return False
        except Exception as e:
            if "password" in str(e).lower() or "encrypted" in str(e).lower():
                logger.info("Archive is password protected")
                password = await self._request_password(job)
                if password:
                    job.password = password
                    return await self._extract_with_password(input_path, job, suffix)
            logger.error(f"Archive extraction failed: {e}")
            return False
    
    async def _extract_zip(self, input_path: Path, job: Job, password: str = None) -> bool:
        try:
            with zipfile.ZipFile(str(input_path), 'r') as zf:
                if password:
                    zf.setpassword(password.encode())
                zf.extractall(str(job.extracted_dir))
            logger.info("ZIP extracted successfully")
            return True
        except Exception as e:
            raise e
    
    async def _extract_rar(self, input_path: Path, job: Job, password: str = None) -> bool:
        try:
            with rarfile.RarFile(str(input_path)) as rf:
                if password:
                    rf.setpassword(password)
                rf.extractall(str(job.extracted_dir))
            logger.info("RAR extracted successfully")
            return True
        except Exception as e:
            raise e
    
    async def _extract_7z(self, input_path: Path, job: Job, password: str = None) -> bool:
        try:
            with py7zr.SevenZipFile(str(input_path), mode='r', password=password) as szf:
                szf.extractall(str(job.extracted_dir))
            logger.info("7Z extracted successfully")
            return True
        except Exception as e:
            raise e
    
    async def _extract_tar(self, input_path: Path, job: Job) -> bool:
        try:
            with tarfile.open(str(input_path), 'r:*') as tf:
                tf.extractall(str(job.extracted_dir))
            logger.info("TAR extracted successfully")
            return True
        except Exception as e:
            raise e
    
    async def _extract_with_password(self, input_path: Path, job: Job, suffix: str) -> bool:
        if suffix == ".zip":
            return await self._extract_zip(input_path, job, job.password)
        elif suffix == ".rar":
            return await self._extract_rar(input_path, job, job.password)
        elif suffix in [".7z", ".7zip"]:
            return await self._extract_7z(input_path, job, job.password)
        return False
    
    async def _request_password(self, job: Job) -> Optional[str]:
        if self._password_callback:
            return await self._password_callback(job)
        return None

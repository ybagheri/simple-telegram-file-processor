import asyncio
from pathlib import Path
from core.job import Job
from core.logger import get_logger

logger = get_logger(__name__)

class AudioProcessor:
    async def process(self, job: Job) -> bool:
        logger.info(f"AudioProcessor processing: {job.job_id}")
        
        input_path = job.input_file
        if not input_path or not input_path.exists():
            logger.error(f"Input file not found: {input_path}")
            return False
        
        success = True
        
        if job.options.get("artist") or job.options.get("title"):
            success = success and await self._set_metadata(
                input_path,
                job.output_dir,
                job.options.get("artist"),
                job.options.get("title")
            )
        
        return success
    
    async def _set_metadata(
        self,
        input_path: Path,
        output_dir: Path,
        artist: str = None,
        title: str = None
    ) -> bool:
        output_file = output_dir / f"{input_path.stem}_meta{input_path.suffix}"
        
        cmd = ["ffmpeg", "-y", "-i", str(input_path)]
        
        if artist:
            cmd.extend(["-metadata", f"artist={artist}"])
        if title:
            cmd.extend(["-metadata", f"title={title}"])
        
        cmd.extend(["-c", "copy", str(output_file)])
        
        try:
            logger.info(f"Setting metadata: artist={artist}, title={title}")
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            await process.communicate()
            return process.returncode == 0
        except Exception as e:
            logger.error(f"Metadata setting failed: {e}")
            return False

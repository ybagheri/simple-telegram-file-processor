import asyncio
from pathlib import Path
from core.job import Job
from core.logger import get_logger

logger = get_logger(__name__)

class VideoProcessor:
    async def process(self, job: Job) -> bool:
        logger.info(f"VideoProcessor processing: {job.job_id}")
        logger.info(f"Input file: {job.input_file}")
        logger.info(f"Output dir: {job.output_dir}")
        
        input_path = job.input_file
        if not input_path or not input_path.exists():
            logger.error(f"Input file not found: {input_path}")
            return False
        
        success = True
        
        # اگر هیچ آپشنی نباشه، فقط کپی کن
        if not job.options or (len(job.options) == 0):
            logger.info("No options, copying file to output")
            import shutil
            output_path = job.output_dir / input_path.name
            shutil.copy2(str(input_path), str(output_path))
            job.output_files.append(output_path)
            logger.info(f"Copied to: {output_path}")
            return True
        
        if "video_mode" in job.options:
            quality = job.options["video_mode"]
            logger.info(f"Changing quality to {quality}p")
            result = await self._change_quality(input_path, job.output_dir, quality)
            if result:
                output_file = job.output_dir / f"{input_path.stem}_{quality}p.mp4"
                job.output_files.append(output_file)
            success = success and result
        
        if job.options.get("extract_mp3", False):
            logger.info("Extracting MP3")
            result = await self._extract_mp3(input_path, job.output_dir)
            if result:
                output_file = job.output_dir / f"{input_path.stem}.mp3"
                job.output_files.append(output_file)
            success = success and result
        
        if job.options.get("extract_m4a", False):
            logger.info("Extracting M4A")
            result = await self._extract_m4a(input_path, job.output_dir)
            if result:
                output_file = job.output_dir / f"{input_path.stem}.m4a"
                job.output_files.append(output_file)
            success = success and result
        
        if job.options.get("extract_voice", False):
            logger.info("Extracting Voice")
            result = await self._extract_voice(input_path, job.output_dir)
            if result:
                output_file = job.output_dir / f"{input_path.stem}_voice.ogg"
                job.output_files.append(output_file)
            success = success and result
        
        if job.options.get("add_logo", False):
            logger.info("Adding logo")
            logo_path = self._get_logo_path()
            if logo_path:
                result = await self._add_logo(input_path, logo_path, job.output_dir)
                if result:
                    output_file = job.output_dir / f"{input_path.stem}_logo.mp4"
                    job.output_files.append(output_file)
                success = success and result
        
        return success
    
    async def _change_quality(self, input_path: Path, output_dir: Path, quality: str) -> bool:
        output_file = output_dir / f"{input_path.stem}_{quality}p.mp4"
        logger.info(f"Output will be: {output_file}")
        
        quality_map = {
            "1080": "1920:1080",
            "720": "1280:720",
            "480": "854:480",
            "360": "640:360",
        }
        
        scale = quality_map.get(quality, "1280:720")
        
        cmd = [
            "ffmpeg", "-y",
            "-i", str(input_path),
            "-vf", f"scale={scale}",
            "-c:v", "libx264",
            "-crf", "23",
            "-preset", "medium",
            "-c:a", "aac",
            "-b:a", "128k",
            str(output_file)
        ]
        
        return await self._run_ffmpeg(cmd)
    
    async def _extract_mp3(self, input_path: Path, output_dir: Path) -> bool:
        output_file = output_dir / f"{input_path.stem}.mp3"
        
        cmd = [
            "ffmpeg", "-y",
            "-i", str(input_path),
            "-vn",
            "-acodec", "libmp3lame",
            "-ab", "320k",
            str(output_file)
        ]
        
        return await self._run_ffmpeg(cmd)
    
    async def _extract_m4a(self, input_path: Path, output_dir: Path) -> bool:
        output_file = output_dir / f"{input_path.stem}.m4a"
        
        cmd = [
            "ffmpeg", "-y",
            "-i", str(input_path),
            "-vn",
            "-acodec", "aac",
            "-ab", "256k",
            str(output_file)
        ]
        
        return await self._run_ffmpeg(cmd)
    
    async def _extract_voice(self, input_path: Path, output_dir: Path) -> bool:
        output_file = output_dir / f"{input_path.stem}_voice.ogg"
        
        cmd = [
            "ffmpeg", "-y",
            "-i", str(input_path),
            "-vn",
            "-acodec", "libopus",
            "-b:a", "16k",
            "-ac", "1",
            "-ar", "16000",
            str(output_file)
        ]
        
        return await self._run_ffmpeg(cmd)
    
    async def _add_logo(self, input_path: Path, logo_path: Path, output_dir: Path) -> bool:
        output_file = output_dir / f"{input_path.stem}_logo.mp4"
        
        cmd = [
            "ffmpeg", "-y",
            "-i", str(input_path),
            "-i", str(logo_path),
            "-filter_complex", "overlay=10:10",
            "-codec:a", "copy",
            str(output_file)
        ]
        
        return await self._run_ffmpeg(cmd)
    
    def _get_logo_path(self) -> Path:
        from config import PATHS
        logo_dir = PATHS["logo"]
        png_files = list(logo_dir.glob("*.png"))
        if png_files:
            return png_files[0]
        return None
    
    async def _run_ffmpeg(self, cmd: list) -> bool:
        try:
            logger.info(f"Running: {' '.join(cmd)}")
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await process.communicate()
            
            if process.returncode == 0:
                logger.info("ffmpeg completed successfully")
                return True
            else:
                error_msg = stderr.decode() if stderr else "Unknown error"
                logger.error(f"ffmpeg failed: {error_msg[:200]}")
                return False
        except Exception as e:
            logger.error(f"ffmpeg error: {e}")
            return False

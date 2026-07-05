import shutil
from pathlib import Path
from core.job import Job
from core.logger import get_logger
from utils.files import get_file_size_mb

logger = get_logger(__name__)

class PDFProcessor:
    async def process(self, job: Job) -> bool:
        logger.info(f"PDFProcessor processing: {job.job_id}")
        
        input_path = job.input_file
        if not input_path or not input_path.exists():
            logger.error(f"Input file not found: {input_path}")
            return False
        
        size_mb = get_file_size_mb(input_path)
        
        if size_mb > 10:
            logger.info(f"PDF is large ({size_mb:.1f}MB), compressing...")
            return await self._compress(input_path, job.output_dir)
        else:
            logger.info(f"PDF size OK ({size_mb:.1f}MB), copying...")
            output_path = job.output_dir / input_path.name
            shutil.copy2(str(input_path), str(output_path))
            job.output_files.append(output_path)
            return True
    
    async def _compress(self, input_path: Path, output_dir: Path) -> bool:
        output_file = output_dir / f"{input_path.stem}_compressed.pdf"
        
        try:
            import fitz
            doc = fitz.open(str(input_path))
            doc.save(
                str(output_file),
                garbage=4,
                deflate=True,
                clean=True
            )
            doc.close()
            logger.info(f"PDF compressed: {output_file}")
            return True
        except ImportError:
            logger.warning("PyMuPDF not installed, copying without compression")
            shutil.copy2(str(input_path), str(output_file))
            return True
        except Exception as e:
            logger.error(f"PDF compression failed: {e}")
            return False

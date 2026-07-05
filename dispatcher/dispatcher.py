from core.constants import FileType
from core.job import Job
from core.logger import get_logger
from processors.video import VideoProcessor
from processors.audio import AudioProcessor
from processors.pdf import PDFProcessor
from processors.archive import ArchiveProcessor

logger = get_logger(__name__)

class Dispatcher:
    def __init__(self):
        self.processors = {
            FileType.VIDEO: VideoProcessor(),
            FileType.AUDIO: AudioProcessor(),
            FileType.PDF: PDFProcessor(),
            FileType.ARCHIVE: ArchiveProcessor(),
        }
    
    async def dispatch(self, job: Job) -> bool:
        processor = self.processors.get(job.file_type)
        
        if not processor:
            logger.warning(f"No processor for type: {job.file_type}")
            return False
        
        logger.info(f"Dispatching {job.job_id} to {processor.__class__.__name__}")
        return await processor.process(job)

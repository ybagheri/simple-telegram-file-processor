from pathlib import Path
from typing import Optional
from telethon import TelegramClient
from core.logger import get_logger

logger = get_logger(__name__)

class TelegramService:
    def __init__(self, api_id: int, api_hash: str, session_path: str):
        self.session_path = str(session_path)
        Path(session_path).parent.mkdir(parents=True, exist_ok=True)
        
        self.client = TelegramClient(self.session_path, api_id, api_hash)
        logger.info(f"TelegramService initialized: {self.session_path}")
    
    async def start(self):
        await self.client.start()
        me = await self.client.get_me()
        logger.info(f"Started as: {me.first_name}")
    
    async def stop(self):
        await self.client.disconnect()
    
    async def download_file(self, message, destination: Path) -> Optional[Path]:
        try:
            destination.parent.mkdir(parents=True, exist_ok=True)
            file_path = await self.client.download_media(message, str(destination))
            if file_path:
                return Path(file_path)
        except Exception as e:
            logger.error(f"Download failed: {e}")
        return None
    
    async def upload_document(self, file_path: Path, group_id: int, caption: str = None) -> Optional[object]:
        """آپلود به صورت فایل (document)"""
        try:
            if file_path.exists():
                return await self.client.send_file(
                    group_id,
                    str(file_path),
                    caption=caption,
                    force_document=True
                )
        except Exception as e:
            logger.error(f"Document upload failed: {e}")
        return None
    
    async def upload_video(self, file_path: Path, group_id: int, caption: str = None) -> Optional[object]:
        """آپلود به صورت ویدیو با thumbnail"""
        try:
            if file_path.exists():
                # آپلود به صورت ویدیو - تلگرام خودش thumbnail میسازه
                return await self.client.send_file(
                    group_id,
                    str(file_path),
                    caption=caption,
                    supports_streaming=True,
                    thumb=None  # تلگرام auto-generate thumbnail
                )
        except Exception as e:
            logger.error(f"Video upload failed: {e}")
        return None
    
    async def upload_audio(self, file_path: Path, group_id: int, caption: str = None) -> Optional[object]:
        """آپلود به صورت فایل صوتی"""
        try:
            if file_path.exists():
                return await self.client.send_file(
                    group_id,
                    str(file_path),
                    caption=caption,
                    attributes=None  # تلگرام خودش تشخیص میده
                )
        except Exception as e:
            logger.error(f"Audio upload failed: {e}")
        return None
    
    async def upload_file_with_caption(self, file_path: Path, group_id: int, caption: str) -> Optional[object]:
        """آپلود هوشمند - تشخیص نوع فایل و ارسال مناسب"""
        try:
            if not file_path.exists():
                return None
            
            suffix = file_path.suffix.lower()
            
            # ویدیو
            if suffix in ['.mp4', '.mkv', '.avi', '.mov', '.webm']:
                logger.info(f"Uploading as VIDEO: {file_path.name}")
                return await self.upload_video(file_path, group_id, caption)
            
            # صوت
            elif suffix in ['.mp3', '.m4a', '.ogg', '.wav', '.flac', '.aac', '.opus']:
                logger.info(f"Uploading as AUDIO: {file_path.name}")
                return await self.upload_audio(file_path, group_id, caption)
            
            # عکس
            elif suffix in ['.jpg', '.jpeg', '.png', '.gif', '.webp']:
                logger.info(f"Uploading as PHOTO: {file_path.name}")
                return await self.client.send_file(
                    group_id,
                    str(file_path),
                    caption=caption
                )
            
            # سایر فایل‌ها به صورت document
            else:
                logger.info(f"Uploading as DOCUMENT: {file_path.name}")
                return await self.upload_document(file_path, group_id, caption)
                
        except Exception as e:
            logger.error(f"Smart upload failed: {e}")
            return None
    
    async def send_message(self, group_id: int, text: str) -> Optional[object]:
        try:
            return await self.client.send_message(group_id, text)
        except Exception as e:
            logger.error(f"Send failed: {e}")
        return None
    
    async def get_messages(self, group_id: int, ids: int) -> Optional[object]:
        try:
            return await self.client.get_messages(group_id, ids=ids)
        except Exception as e:
            logger.error(f"Get message failed: {e}")
        return None

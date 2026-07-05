import json
import asyncio
from pathlib import Path
from telethon import events
from core.constants import MessageType, JobStatus
from core.protocol import Protocol
from core.job import Job
from core.logger import get_logger
from config import API_ID, API_HASH, SESSION_PATH, GROUP_ID
from services.telegram import TelegramService
from dispatcher.dispatcher import Dispatcher
from utils.filetype import detect_file_type

logger = get_logger(__name__)

class Worker:
    def __init__(self):
        self.telegram = TelegramService(API_ID, API_HASH, SESSION_PATH)
        self.dispatcher = Dispatcher()
        self.active_jobs = {}
    
    async def start(self):
        await self.telegram.start()
        logger.info("Worker started")
        
        @self.telegram.client.on(events.NewMessage(chats=GROUP_ID))
        async def handler(event):
            try:
                await self.process_message(event.message)
            except Exception as e:
                logger.error(f"Handler error: {e}")
        
        logger.info(f"Listening on group {GROUP_ID}")
        await self.telegram.client.run_until_disconnected()
    
    async def process_message(self, message):
        # فایل‌های جدید با caption JSON
        if message.document and message.text:
            try:
                data = Protocol.decode(message.text)
                if Protocol.is_valid(data) and data.get("type") == MessageType.JOB:
                    await self.handle_job(
                        data.get("user_id"),
                        data.get("data", {}),
                        message
                    )
            except json.JSONDecodeError:
                pass
        
        # پیام‌های متنی
        elif message.text:
            try:
                data = Protocol.decode(message.text)
                if not Protocol.is_valid(data):
                    return
                
                msg_type = data.get("type")
                user_id = data.get("user_id")
                msg_data = data.get("data", {})
                
                if msg_type == MessageType.PASSWORD_RESPONSE:
                    await self.handle_password(user_id, msg_data)
            except json.JSONDecodeError:
                pass
    
    async def handle_job(self, user_id, data, message):
        job = None
        try:
            file_name = data.get("file_name", "unknown")
            file_type = detect_file_type(data.get("mime_type", ""), Path(file_name).suffix)
            options = data.get("options", {})
            
            logger.info(f"New job - User: {user_id}, File: {file_name}, Type: {file_type}")
            
            job = Job(
                user_id=user_id,
                message_id=data.get("message_id", 0),
                file_type=file_type,
                options=options
            )
            self.active_jobs[job.job_id] = job
            
            # اطلاع‌رسانی شروع
            await self.telegram.send_message(GROUP_ID, Protocol.encode(
                MessageType.INFO, user_id,
                {"message": f"شروع پردازش: {file_name}"},
                job.job_id
            ))
            
            # دانلود
            input_path = job.input_dir / file_name
            downloaded = await self.telegram.download_file(message, input_path)
            
            if not downloaded:
                return await self.fail_job(job, "خطای دانلود فایل")
            
            job.input_file = downloaded
            job.status = JobStatus.PROCESSING
            
            logger.info(f"File downloaded, processing...")
            
            # پردازش
            if await self.dispatcher.dispatch(job):
                await self.complete_job(job)
            else:
                await self.fail_job(job, "خطای پردازش فایل")
                
        except Exception as e:
            logger.error(f"Job error: {e}", exc_info=True)
            if job:
                await self.fail_job(job, str(e))
    
    async def complete_job(self, job):
        job.status = JobStatus.COMPLETED
        output_files = []
        
        # جمع‌آوری فایل‌های خروجی
        for f in job.output_dir.glob("*"):
            if f.is_file():
                output_files.append(f)
        
        if not output_files:
            for f in job.base_dir.rglob("*"):
                if f.is_file() and f != job.input_file:
                    output_files.append(f)
        
        if not output_files:
            return await self.fail_job(job, "فایل خروجی تولید نشد")
        
        # ارسال پیام متنی نتیجه
        await self.telegram.send_message(GROUP_ID, Protocol.encode(
            MessageType.RESULT, job.user_id,
            {"caption": f"✅ پردازش با موفقیت انجام شد!\nتعداد فایل‌های خروجی: {len(output_files)}"},
            job.job_id
        ))
        
        # آپلود فایل‌های خروجی با caption JSON
        for f in output_files:
            logger.info(f"Uploading: {f.name}")
            
            caption = Protocol.encode(
                MessageType.RESULT, job.user_id,
                {"caption": f"✅ {f.name}"},
                job.job_id
            )
            
            await self.telegram.upload_file_with_caption(f, GROUP_ID, caption)
        
        logger.info(f"Job {job.job_id} completed, {len(output_files)} files uploaded")
        self.cleanup_job(job)
    
    async def fail_job(self, job, error):
        job.status = JobStatus.FAILED
        logger.error(f"Job {job.job_id} failed: {error}")
        await self.telegram.send_message(GROUP_ID, Protocol.encode(
            MessageType.ERROR, job.user_id,
            {"message": f"❌ {error}"},
            job.job_id
        ))
        self.cleanup_job(job)
    
    def cleanup_job(self, job):
        try:
            job.cleanup()
        except:
            pass
        self.active_jobs.pop(job.job_id, None)
    
    async def handle_password(self, user_id, data):
        password = data.get("password")
        for job_id, job in self.active_jobs.items():
            if job.user_id == user_id and job.status == JobStatus.PASSWORD_NEEDED:
                job.password = password
                job.status = JobStatus.PROCESSING
                if await self.dispatcher.dispatch(job):
                    await self.complete_job(job)
                else:
                    await self.fail_job(job, "خطای پردازش")
                break

async def main():
    await Worker().start()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Stopped by user")
    except Exception as e:
        logger.error(f"Crashed: {e}", exc_info=True)

import json
import asyncio
import tempfile
import os
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import Message
from core.constants import MessageType
from core.protocol import Protocol
from core.logger import get_logger
from config import BOT_TOKEN, GROUP_ID

logger = get_logger(__name__)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

user_passwords = {}
user_settings = {}

# ==================== COMMANDS ====================

@dp.message(Command("start"))
async def cmd_start(message: Message):
    await message.reply(
        "سلام! 👋\n\n"
        "من ربات پردازش فایل هستم.\n"
        "فایل خود را ارسال کنید تا پردازش شود.\n\n"
        "فرمت‌های پشتیبانی شده:\n"
        "🎬 ویدیو - 🎵 صدا - 📄 PDF - 📦 آرشیو - 🖼️ عکس\n\n"
        "تنظیمات:\n"
        "/video_720 - /video_1080 - /extract_mp3 - /extract_m4a\n"
        "/extract_voice - /add_logo - /settings - /clear"
    )

@dp.message(Command("help"))
async def cmd_help(message: Message):
    await cmd_start(message)

@dp.message(Command("video_720"))
async def set_video_720(message: Message):
    user_settings.setdefault(message.from_user.id, {})["video_mode"] = "720"
    await message.reply("✅ تنظیم شد: تبدیل ویدیو به 720p")

@dp.message(Command("video_1080"))
async def set_video_1080(message: Message):
    user_settings.setdefault(message.from_user.id, {})["video_mode"] = "1080"
    await message.reply("✅ تنظیم شد: تبدیل ویدیو به 1080p")

@dp.message(Command("extract_mp3"))
async def set_extract_mp3(message: Message):
    user_settings.setdefault(message.from_user.id, {})["extract_mp3"] = True
    await message.reply("✅ تنظیم شد: استخراج MP3")

@dp.message(Command("extract_m4a"))
async def set_extract_m4a(message: Message):
    user_settings.setdefault(message.from_user.id, {})["extract_m4a"] = True
    await message.reply("✅ تنظیم شد: استخراج M4A")

@dp.message(Command("extract_voice"))
async def set_extract_voice(message: Message):
    user_settings.setdefault(message.from_user.id, {})["extract_voice"] = True
    await message.reply("✅ تنظیم شد: استخراج Voice")

@dp.message(Command("add_logo"))
async def set_add_logo(message: Message):
    user_settings.setdefault(message.from_user.id, {})["add_logo"] = True
    await message.reply("✅ تنظیم شد: افزودن لوگو")

@dp.message(Command("settings"))
async def show_settings(message: Message):
    settings = user_settings.get(message.from_user.id, {})
    if not settings:
        await message.reply("❌ هیچ تنظیماتی فعال نیست.")
        return
    text = "⚙️ تنظیمات فعلی:\n\n"
    for key, value in settings.items():
        text += f"✅ {key}\n" if value == True else f"✅ {key}: {value}\n"
    await message.reply(text)

@dp.message(Command("clear"))
async def clear_settings(message: Message):
    user_settings.pop(message.from_user.id, None)
    await message.reply("✅ تنظیمات پاک شد.")

# ==================== BRIDGE HANDLER ====================

@dp.message(F.chat.id == GROUP_ID)
async def bridge_handler(message: Message):
    """پردازش پیام‌های گروه Bridge"""
    
    # فایل‌های مدیا با caption
    if message.caption and (message.document or message.video or message.audio or message.photo):
        await handle_bridge_media(message)
        return
    
    # پیام‌های متنی
    if message.text:
        await handle_bridge_text(message)
        return

async def handle_bridge_media(message: Message):
    """کپی مدیا از Bridge به کاربر"""
    try:
        data = json.loads(message.caption)
        
        if not Protocol.is_valid(data):
            return
        
        if data.get("type") != MessageType.RESULT:
            return
        
        user_id = data.get("user_id")
        msg_data = data.get("data", {})
        
        logger.info(f"Forwarding media to user {user_id}")
        
        # استفاده از copy_message که نوع مدیا رو حفظ می‌کنه
        await bot.copy_message(
            chat_id=user_id,
            from_chat_id=GROUP_ID,
            message_id=message.message_id,
            caption=msg_data.get("caption", "✅ فایل پردازش شده")
        )
        
        logger.info(f"Media forwarded to user {user_id}")
        
    except json.JSONDecodeError:
        pass
    except Exception as e:
        logger.error(f"Error forwarding media: {e}", exc_info=True)

async def handle_bridge_text(message: Message):
    """پردازش پیام‌های متنی JSON"""
    try:
        data = json.loads(message.text)
        if not Protocol.is_valid(data):
            return
        
        msg_type = data.get("type")
        user_id = data.get("user_id")
        msg_data = data.get("data", {})
        
        if msg_type == MessageType.RESULT:
            await bot.send_message(user_id, msg_data.get("caption", "✅ پردازش انجام شد"))
        elif msg_type == MessageType.ERROR:
            await bot.send_message(user_id, msg_data.get("message", "❌ خطا"))
        elif msg_type == MessageType.INFO:
            info = msg_data.get("message", "")
            if info:
                await bot.send_message(user_id, f"ℹ️ {info}")
        elif msg_type == MessageType.PASSWORD_REQUEST:
            await bot.send_message(user_id, "🔐 رمز را وارد کنید:")
            user_passwords[user_id] = "waiting"
    
    except json.JSONDecodeError:
        pass
    except Exception as e:
        logger.error(f"Bridge text error: {e}", exc_info=True)

# ==================== USER HANDLER ====================

@dp.message(F.chat.type == "private")
async def user_handler(message: Message):
    """پردازش پیام‌های کاربران"""
    
    if user_passwords.get(message.from_user.id) == "waiting":
        await handle_password_response(message)
        return
    
    if message.document or message.video or message.audio or message.photo:
        await handle_user_file(message)
    elif message.text and not (message.text or "").startswith("/"):
        await message.reply("❌ لطفاً یک فایل ارسال کنید.")

async def handle_password_response(message: Message):
    user_id = message.from_user.id
    password = (message.text or "").strip()
    user_passwords.pop(user_id, None)
    
    await bot.send_message(
        GROUP_ID,
        Protocol.encode(MessageType.PASSWORD_RESPONSE, user_id, {"password": password})
    )
    await message.reply("✅ رمز ارسال شد.")

async def handle_user_file(message: Message):
    """دریافت فایل از کاربر"""
    user_id = message.from_user.id
    
    if message.document:
        file_id = message.document.file_id
        file_name = message.document.file_name or "unknown"
        mime_type = message.document.mime_type or ""
    elif message.video:
        file_id = message.video.file_id
        file_name = message.video.file_name or "video.mp4"
        mime_type = message.video.mime_type or "video/mp4"
    elif message.audio:
        file_id = message.audio.file_id
        file_name = message.audio.file_name or "audio.mp3"
        mime_type = message.audio.mime_type or "audio/mpeg"
    elif message.photo:
        file_id = message.photo[-1].file_id
        file_name = f"photo.jpg"
        mime_type = "image/jpeg"
    else:
        return
    
    caption = message.caption or ""
    text = message.text or ""
    combined_text = (caption + " " + text).lower()
    
    options = dict(user_settings.get(user_id, {}))
    
    if "720" in combined_text:
        options["video_mode"] = "720"
    if "1080" in combined_text:
        options["video_mode"] = "1080"
    if "mp3" in combined_text:
        options["extract_mp3"] = True
    if "m4a" in combined_text:
        options["extract_m4a"] = True
    if "voice" in combined_text:
        options["extract_voice"] = True
    if "logo" in combined_text:
        options["add_logo"] = True
    
    try:
        status_msg = await message.reply("⏳ در حال دریافت فایل...")
        
        file_obj = await bot.get_file(file_id)
        temp_dir = tempfile.mkdtemp()
        temp_path = os.path.join(temp_dir, file_name)
        await bot.download_file(file_obj.file_path, temp_path)
        
        await status_msg.edit_text("📤 در حال ارسال...")
        
        job_data = json.dumps({
            "project": "IELTS",
            "version": 1,
            "type": "job",
            "user_id": user_id,
            "data": {
                "file_name": file_name,
                "mime_type": mime_type,
                "options": options,
            }
        }, ensure_ascii=False)
        
        with open(temp_path, 'rb') as f:
            await bot.send_document(
                GROUP_ID,
                types.FSInputFile(temp_path, filename=file_name),
                caption=job_data
            )
        
        os.remove(temp_path)
        os.rmdir(temp_dir)
        
        await status_msg.edit_text(f"✅ فایل دریافت شد.\n📁 {file_name}")
        
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        await message.reply(f"❌ خطا: {str(e)}")

async def main():
    logger.info("🤖 Bot starting...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped")
    except Exception as e:
        logger.error(f"Bot crashed: {e}", exc_info=True)

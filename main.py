import os
import yt_dlp
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackQueryHandler, ContextTypes

# ඔයාගේ API Token එක මෙතන තියෙන ' ' ලකුණු දෙක ඇතුළට දාන්න
TOKEN = '8784993963:AAFVPC8Pr7GC_cV8sI_iPb1F8reIYFYN9_g'

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 **ShenT Hub Downloader** වෙත සාදරයෙන් පිළිගන්න!\n\nYouTube link එකක් එවන්න, මම ඒක මෙතනටම එවන්නම්.")

async def get_qualities(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text
    if "youtube.com" not in url and "youtu.be" not in url:
        await update.message.reply_text("කරුණාකර නිවැරදි YouTube ලින්ක් එකක් එවන්න.")
        return

    msg = await update.message.reply_text("🔍 වීඩියෝව පරීක්ෂා කරමින් පවතී...")

    ydl_opts = {'quiet': True}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        try:
            info = ydl.extract_info(url, download=False)
            formats = info.get('formats', [])
            keyboard = []
            seen_res = set()

            for f in formats:
                res = f.get('height')
                if res and res not in seen_res and f.get('ext') == 'mp4':
                    seen_res.add(res)
                    label = f"🎬 {res}p (MP4)"
                    keyboard.append([InlineKeyboardButton(label, callback_data=f"{f['format_id']}|{url}")])

            reply_markup = InlineKeyboardMarkup(keyboard)
            await msg.edit_text("📥 ඔයාට අවශ්‍ය Quality එක තෝරන්න:", reply_markup=reply_markup)
        except Exception as e:
            await msg.edit_text(f"වැරද්දක් වුණා: {str(e)}")

async def button_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    f_code, url = query.data.split('|')

    await query.edit_message_text("⏳ වීඩියෝව සකසමින් පවතී... (මේකට විනාඩි කිහිපයක් යන්න පුළුවන්)")

    file_name = f"video_{query.from_user.id}.mp4"
    ydl_opts = {
        'format': f"{f_code}+bestaudio/best",
        'outtmpl': file_name,
        'merge_output_format': 'mp4',
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        await query.edit_message_text("🚀 වීඩියෝව Telegram වෙත එවමින් පවතී...")
        with open(file_name, 'rb') as video:
            await context.bot.send_video(chat_id=query.message.chat_id, video=video, caption="මෙන්න ඔයාගේ වීඩියෝව! - ShenT Hub")
        os.remove(file_name)
    except Exception as e:
        await query.edit_message_text(f"Error: {str(e)}")

if __name__ == '__main__':
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), get_qualities))
    app.add_handler(CallbackQueryHandler(button_click))
    app.run_polling()

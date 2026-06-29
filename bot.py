import telebot
from moviepy.editor import VideoFileClip
import os

BOT_TOKEN = '5682982259:AAFApsO6epHR3Ve0wOwzyEduiLK7Jegv6gY'
bot = telebot.TeleBot(BOT_TOKEN)

@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, "أرحب يا زعيم! أرسل لي الفيديو الخام، وبجهزه لك في ثواني.")

@bot.message_handler(content_types=['video'])
def handle_video(message):
    try:
        bot.reply_to(message, "وصل الفيديو يا زعيم! جاري المعالجة... ⏳")
        file_info = bot.get_file(message.video.file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        input_filename = "raw_video.mp4"
        output_filename = "zaeem_edit.mp4"
        with open(input_filename, 'wb') as new_file:
            new_file.write(downloaded_file)
        clip = VideoFileClip(input_filename)
        edited_clip = clip.subclip(0, min(10, clip.duration)) 
        edited_clip.write_videofile(output_filename, codec="libx264", audio_codec="aac")
        with open(output_filename, 'rb') as video_to_send:
            bot.send_video(message.chat.id, video_to_send, caption="تم المونتاج يا زعيم! 🎬🔥")
        clip.close()
        edited_clip.close()
        os.remove(input_filename)
        os.remove(output_filename)
    except Exception as e:
        bot.reply_to(message, "حصل خطأ يا زعيم، جرب فيديو ثاني.")
        print(f"Error: {e}")

bot.infinity_polling()

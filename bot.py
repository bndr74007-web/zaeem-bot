import telebot
from moviepy.editor import VideoFileClip, concatenate_videoclips
import os
import librosa
import soundfile as sf

BOT_TOKEN = os.environ.get('BOT_TOKEN', '5682982259:AAFApsO6epHR3Ve0wOwzyEduiLK7Jegv6gY')
bot = telebot.TeleBot(BOT_TOKEN)

@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, "أرحب يا زعيم! 🎧🎬 أنا الآن أقوى بوت مونتاج. أرسل لي فيديو فيه أكشن وشيلات أو إيقاع سريع، وبخلي اللقطات ترقص على الدقة!")

@bot.message_handler(content_types=['video'])
def handle_video(message):
    input_filename = f"raw_{message.chat.id}.mp4"
    audio_filename = f"temp_audio_{message.chat.id}.wav"
    output_filename = f"zaeem_beat_edit_{message.chat.id}.mp4"
    clip = None
    
    try:
        status_msg = bot.reply_to(message, "وصل الفيديو! جاري الاستماع للإيقاع واستخراج دقات الأكشن... 🎧🔥")
        
        # تحميل الفيديو
        file_info = bot.get_file(message.video.file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        with open(input_filename, 'wb') as new_file:
            new_file.write(downloaded_file)
            
        bot.edit_message_text("جاري تحليل الموجات الصوتية بالذكاء الاصطناعي... 🧠🔊", message.chat.id, status_msg.message_id)
        
        # استخراج الصوت عشان البوت يسمعه
        clip = VideoFileClip(input_filename)
        clip.audio.write_audiofile(audio_filename, logger=None)
        
        # استخراج أماكن الإيقاع (Beats) باستخدام Librosa
        y, sr = librosa.load(audio_filename, sr=None)
        tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
        beat_times = librosa.frames_to_time(beat_frames, sr=sr)
        
        bot.edit_message_text(f"حصلت {len(beat_times)} دقة إيقاع! جاري قص اللقطات ودمجها على الدقة... ✂️🎬", message.chat.id, status_msg.message_id)
        
        # صناعة المونتاج: أخذ لقطة سريعة (0.4 ثانية) عند كل دقة قوية
        subclips = []
        for t in beat_times:
            start_t = max(0, t - 0.2)
            end_t = min(clip.duration, t + 0.2)
            # تجنب تداخل اللقطات
            if not subclips or start_t >= subclips[-1].end:
                subclips.append(clip.subclip(start_t, end_t))
                
            # نأخذ أول 15 لقطة إيقاعية عشان ما يصير الفيديو طويل والسيرفر يعلق
            if len(subclips) >= 15:
                break
                
        if len(subclips) > 0:
            final_clip = concatenate_videoclips(subclips)
            final_clip.write_videofile(
                output_filename, 
                codec="libx264", 
                audio_codec="aac",
                temp_audiofile=f"temp_process_{message.chat.id}.mp3",
                remove_temp=True,
                logger=None
            )
            
            bot.edit_message_text("المونتاج الخرافي جاهز! جاري الإرسال... 🚀", message.chat.id, status_msg.message_id)
            with open(output_filename, 'rb') as video_to_send:
                bot.send_video(message.chat.id, video_to_send, caption="تفضل المونتاج على الإيقاع يا زعيم! وااااو صح؟ 🤯🎬")
                
            final_clip.close()
        else:
            bot.reply_to(message, "الفيديو ما فيه إيقاع واضح يا زعيم، جرب فيديو فيه موسيقى حماسية أو شيلات قوية.")

    except Exception as e:
        bot.reply_to(message, f"المعذرة، واجهت مشكلة في تحليل الإيقاع. الخطأ: {str(e)}")
        print(f"Error: {str(e)}")

    finally:
        # تنظيف السيرفر
        if clip: clip.close()
        for f in [input_filename, audio_filename, output_filename]:
            if os.path.exists(f):
                try: os.remove(f)
                except: pass

bot.infinity_polling()

import telebot
from moviepy.editor import VideoFileClip
import os

# الكود الحين مجهز ليقرأ التوكن تلقائياً من الـ Secrets لحماية السيرفر
# أو يمكنك استبدال السطر التالي بـ BOT_TOKEN = 'توكن_حقك' إذا لم تفعل الـ Secrets
BOT_TOKEN = os.environ.get('BOT_TOKEN', '5682982259:AAFApsO6epHR3Ve0wOwzyEduiLK7Jegv6gY')
bot = telebot.TeleBot(BOT_TOKEN)

@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, "أرحب يا زعيم! 🎬🔥 مخرج الزعيم الخرافي جاهز للعمل. أرسل لي أي فيديو خام (يفضل أقل من 20 ميجا) وبسوي لك عليه مونتاج سينمائي تلقائي فوراً!")

@bot.message_handler(content_types=['video'])
def handle_video(message):
    input_filename = f"raw_{message.chat.id}.mp4"
    output_filename = f"zaeem_{message.chat.id}.mp4"
    clip = None
    edited_clip = None
    
    try:
        # 1. إشعار المستخدم ببدء العمل السحابي
        status_msg = bot.reply_to(message, "وصل الفيديو يا زعيم! جاري سحبه للسيرفر والبدء في المعالجة السينمائية... ⏳🎬")
        
        # 2. تحميل الفيديو من سيرفرات تليجرام
        file_info = bot.get_file(message.video.file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        
        with open(input_filename, 'wb') as new_file:
            new_file.write(downloaded_file)
            
        # 3. المونتاج الخرافي (قص أول 10 ثوانٍ كمرحلة أولى وضبط الجودة)
        bot.edit_message_text("جاري طحن الفيديو وقص لقطات الأكشن... 🛠️🔥", message.chat.id, status_msg.message_id)
        
        # فتح ملف الفيديو عبر MoviePy مع تفعيل الـ Audio والمزامنة المستقرة
        clip = VideoFileClip(input_filename, audio=True)
        end_time = min(10, clip.duration)
        
        # قص المقطع وتجهيزه
        edited_clip = clip.subclip(0, end_time)
        
        # الكتابة إلى ملف جديد مع إعدادات متوافقة 100% مع السيرفرات السحابية والتليجرام
        # أضفت خيار temp_audiofile لمنع مشاكل الصلاحيات في السيرفر
        edited_clip.write_videofile(
            output_filename, 
            codec="libx264", 
            audio_codec="aac",
            temp_audiofile=f"temp_{message.chat.id}.mp3",
            remove_temp=True,
            logger=None # إخفاء السجلات الطويلة لتسريع السيرفر
        )
        
        # 4. إرسال النتيجة النهائية للزعيم
        bot.edit_message_text("اكتمل المونتاج! جاري الرفع لك يا زعيم... 🚀", message.chat.id, status_msg.message_id)
        with open(output_filename, 'rb') as video_to_send:
            bot.send_video(
                message.chat.id, 
                video_to_send, 
                caption="تفضل يا زعيم، مقطع الأكشن ممنتج وجاهز للنشر! 🎬🍿\n\nتمت المعالجة عبر سيرفرك السحابي بنجاح.",
                reply_to_message_id=message.message_id
            )
            
        # حذف رسالة الحالة المؤقتة
        bot.delete_message(message.chat.id, status_msg.message_id)

    except Exception as e:
        error_message = f"المعذرة يا زعيم، حصل خطأ أثناء المونتاج البرمجي.\n\nنوع الخطأ: {str(e)}"
        bot.reply_to(message, error_message)
        print(f"CRITICAL ERROR: {str(e)}") # يطبع لك المشكلة بالملي في الكونسول إذا تشتي تشوفها

    finally:
        # 5. التنظيف العميق لعدم استهلاك مساحة السيرفر (الحفاظ على استقرار البوت 24 ساعة)
        if clip:
            clip.close()
        if edited_clip:
            edited_clip.close()
            
        for file in [input_filename, output_filename]:
            if os.path.exists(file):
                try:
                    os.remove(file)
                except:
                    pass

bot.infinity_polling()

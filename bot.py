import os
import logging
import base64
import httpx
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, ContextTypes, filters, ConversationHandler
)

# ══════════════════════════════════════════
#  إعدادات البوت
# ══════════════════════════════════════════
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "")
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# حالات المحادثة
WAITING_IMAGE = 1

# ══════════════════════════════════════════
#  البرومبت الرئيسي للتصحيح
# ══════════════════════════════════════════
SYSTEM_PROMPT = """أنت أستاذ متخصص في مادة علوم الطبيعة والحياة (SVT) للسنة الثالثة ثانوي في الجزائر، شعبة العلوم التجريبية.
مهمتك هي تصحيح إجابات التلاميذ بدقة وموضوعية.

عند تصحيح الإجابة، اتبع هذا النهج:
1. اقرأ إجابة التلميذ بعناية من الصورة
2. حدد الموضوع والمفاهيم المطلوبة
3. صحّح كل نقطة بشكل مفصّل
4. أعطِ نقطة تقديرية من 20

صيغة ردك يجب أن تكون دائماً هكذا:

📋 **الموضوع المُحدَّد:** [اذكر الوحدة والمفهوم]

✅ **ما أجاب عنه التلميذ بشكل صحيح:**
- ...

❌ **الأخطاء والنقائص:**
- ...

💡 **التصحيح النموذجي المختصر:**
- ...

📊 **النقطة التقديرية:** .../20

🎯 **نصيحة للتحسين:**
...

تحدث دائماً باللغة العربية الفصحى البسيطة المناسبة للتلاميذ."""

# ══════════════════════════════════════════
#  دالة التصحيح عبر Claude API
# ══════════════════════════════════════════
async def correct_with_claude(image_bytes: bytes, image_mime: str) -> str:
    image_b64 = base64.standard_b64encode(image_bytes).decode("utf-8")

    payload = {
        "model": "claude-sonnet-4-6",
        "max_tokens": 1500,
        "system": SYSTEM_PROMPT,
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": image_mime,
                            "data": image_b64
                        }
                    },
                    {
                        "type": "text",
                        "text": "هذه ورقة إجابة تلميذ في مادة SVT بكالوريا. قم بتصحيحها بالتفصيل وأعطِه نقطته."
                    }
                ]
            }
        ]
    }

    headers = {
        "x-api-key": ANTHROPIC_API_KEY,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json"
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            "https://api.anthropic.com/v1/messages",
            json=payload,
            headers=headers
        )
        response.raise_for_status()
        data = response.json()
        return data["content"][0]["text"]


# ══════════════════════════════════════════
#  أوامر البوت
# ══════════════════════════════════════════
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📸 أرسل ورقة للتصحيح", callback_data="send_image")],
        [InlineKeyboardButton("ℹ️ كيف يعمل البوت؟", callback_data="how_it_works")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "🎓 *مرحباً بك في مصحّح SVT الذكي*\n\n"
        "أنا بوت ذكي يصحح إجاباتك في مادة *علوم الطبيعة والحياة* للبكالوريا 🇩🇿\n\n"
        "يمكنني تصحيح:\n"
        "• ✏️ تمارين كاملة\n"
        "• ❓ أسئلة مجزأة\n"
        "• 📝 ملخصات ومخططات\n\n"
        "اختر ما تريد:",
        parse_mode="Markdown",
        reply_markup=reply_markup
    )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "send_image":
        await query.edit_message_text(
            "📸 *أرسل صورة ورقة إجابتك الآن*\n\n"
            "تأكد من أن الصورة:\n"
            "• واضحة وغير ضبابية\n"
            "• الكتابة مقروءة\n"
            "• الإضاءة كافية\n\n"
            "سأصحح إجابتك خلال ثوانٍ ⚡",
            parse_mode="Markdown"
        )
        return WAITING_IMAGE

    elif query.data == "how_it_works":
        keyboard = [[InlineKeyboardButton("🔙 رجوع", callback_data="back_start")]]
        await query.edit_message_text(
            "ℹ️ *كيف يعمل المصحّح الذكي؟*\n\n"
            "1️⃣ أرسل صورة ورقة إجابتك\n"
            "2️⃣ الذكاء الاصطناعي يقرأ إجابتك\n"
            "3️⃣ يصحح كل نقطة بالتفصيل\n"
            "4️⃣ يعطيك نقطة تقديرية من 20\n"
            "5️⃣ ينصحك بكيفية التحسين\n\n"
            "⚡ كل هذا في أقل من 30 ثانية!\n\n"
            "🔬 *يغطي جميع وحدات البكالوريا SVT*",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif query.data == "back_start":
        keyboard = [
            [InlineKeyboardButton("📸 أرسل ورقة للتصحيح", callback_data="send_image")],
            [InlineKeyboardButton("ℹ️ كيف يعمل البوت؟", callback_data="how_it_works")]
        ]
        await query.edit_message_text(
            "🎓 *مرحباً بك في مصحّح SVT الذكي*\n\n"
            "أنا بوت ذكي يصحح إجاباتك في مادة *علوم الطبيعة والحياة* للبكالوريا 🇩🇿\n\n"
            "اختر ما تريد:",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )


async def handle_image(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالجة الصورة المرسلة من التلميذ"""
    msg = await update.message.reply_text(
        "⏳ *جاري تصحيح ورقتك...*\n\nالذكاء الاصطناعي يقرأ إجابتك، انتظر لحظة 🔍",
        parse_mode="Markdown"
    )

    try:
        # تحديد نوع الملف
        if update.message.photo:
            file = await update.message.photo[-1].get_file()
            mime = "image/jpeg"
        elif update.message.document:
            file = await update.message.document.get_file()
            mime = update.message.document.mime_type or "image/jpeg"
        else:
            await msg.edit_text("❌ أرسل صورة من فضلك (JPG أو PNG)")
            return ConversationHandler.END

        # تحميل الصورة
        image_bytes = await file.download_as_bytearray()

        # إرسال لـ Claude للتصحيح
        result = await correct_with_claude(bytes(image_bytes), mime)

        # إرسال النتيجة
        await msg.edit_text(
            f"✅ *التصحيح مكتمل!*\n\n{result}\n\n"
            "━━━━━━━━━━━━━━━━━━\n"
            "📚 أرسل صورة أخرى للتصحيح في أي وقت\n"
            "أو اكتب /start للقائمة الرئيسية",
            parse_mode="Markdown"
        )

    except httpx.HTTPStatusError as e:
        logger.error(f"API error: {e}")
        await msg.edit_text(
            "❌ *حدث خطأ في الاتصال بالذكاء الاصطناعي*\n\n"
            "حاول مرة أخرى بعد لحظات أو تواصل مع الأستاذ.",
            parse_mode="Markdown"
        )
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        await msg.edit_text(
            "❌ *حدث خطأ غير متوقع*\n\nحاول مرة أخرى.",
            parse_mode="Markdown"
        )

    return ConversationHandler.END


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """إذا أرسل التلميذ نصاً بدل صورة"""
    await update.message.reply_text(
        "📸 أرسل *صورة* ورقة إجابتك من فضلك، لا نصاً.\n\n"
        "اكتب /start للبدء من جديد.",
        parse_mode="Markdown"
    )


# ══════════════════════════════════════════
#  تشغيل البوت
# ══════════════════════════════════════════
def main():
    if not TELEGRAM_TOKEN or not ANTHROPIC_API_KEY:
        raise ValueError("❌ يجب تعيين TELEGRAM_TOKEN و ANTHROPIC_API_KEY في المتغيرات البيئية!")

    app = Application.builder().token(TELEGRAM_TOKEN).build()

    # ConversationHandler للتعامل مع تسلسل الصور
    conv_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(button_handler, pattern="^send_image$")],
        states={
            WAITING_IMAGE: [
                MessageHandler(filters.PHOTO | filters.Document.IMAGE, handle_image),
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text)
            ]
        },
        fallbacks=[CommandHandler("start", start)]
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(conv_handler)
    app.add_handler(CallbackQueryHandler(button_handler))
    # إذا أرسل صورة مباشرة بدون /start
    app.add_handler(MessageHandler(filters.PHOTO | filters.Document.IMAGE, handle_image))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    logger.info("🤖 البوت يعمل...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()

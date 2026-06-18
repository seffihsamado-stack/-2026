# 🤖 مصحّح SVT الذكي — بوت تيليغرام

بوت ذكي يصحح إجابات تلاميذ البكالوريا في مادة علوم الطبيعة والحياة باستخدام الذكاء الاصطناعي.

---

## 📁 الملفات

- `bot.py` — الكود الرئيسي للبوت
- `requirements.txt` — المكتبات المطلوبة
- `render.yaml` — إعدادات النشر على Render

---

## 🚀 خطوات النشر على Render.com

### الخطوة 1: إنشاء حساب GitHub ورفع الملفات

1. سجّل على [github.com](https://github.com) (مجاني)
2. اضغط **"New repository"**
3. اسم المستودع: `svt-bot`
4. اختر **Public**
5. اضغط **"Create repository"**
6. ارفع الملفات الثلاثة: `bot.py` و `requirements.txt` و `render.yaml`

### الخطوة 2: النشر على Render

1. سجّل على [render.com](https://render.com) بحساب GitHub
2. اضغط **"New +"** ثم **"Web Service"**
3. اختر **"Build and deploy from a Git repository"**
4. اختر مستودع `svt-bot`
5. في إعدادات الخدمة:
   - **Name:** svt-corrector-bot
   - **Environment:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python bot.py`
   - **Instance Type:** Free

### الخطوة 3: إضافة المتغيرات البيئية

في صفحة الخدمة، اضغط **"Environment"** وأضف:

| Key | Value |
|-----|-------|
| `TELEGRAM_TOKEN` | التوكن من BotFather |
| `ANTHROPIC_API_KEY` | مفتاح API من Anthropic |

### الخطوة 4: تشغيل البوت

اضغط **"Deploy"** وانتظر دقيقتين ← البوت سيعمل! 🎉

---

## 💡 كيف يستخدم التلميذ البوت؟

1. يفتح تيليغرام ويبحث عن اسم البوت
2. يضغط `/start`
3. يختار "أرسل ورقة للتصحيح"
4. يرفع صورة ورقة إجابته
5. يستلم التصحيح الكامل مع النقطة خلال 30 ثانية ⚡

---

## ⚠️ ملاحظات مهمة

- احتفظ بمفاتيح API في مكان آمن، لا تشاركها مع أحد
- رصيد Anthropic المجاني (5$) يكفي لـ 100-200 تصحيح
- Render المجاني يوقف الخدمة بعد 15 دقيقة من عدم الاستخدام (طبيعي)

---

**منصة السامي في العلوم — samisciences.com** 🎓

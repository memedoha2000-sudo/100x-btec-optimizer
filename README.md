# 100x BTEC Optimizer AI

## نشر الموقع
1. ارفع كل ملفات هذا المجلد إلى مستودع GitHub جديد.
2. في Render اختر New + > Blueprint، ثم اربط مستودع GitHub.
3. وافق على إعدادات `render.yaml`.
4. في إعدادات الخدمة أضف `OPENAI_API_KEY` كمفتاح سري. لا تضعه في `index.html` ولا في GitHub.
5. انتظر انتهاء النشر وافتح رابط `onrender.com`.

## محلياً
```bash
pip install -r requirements.txt
export OPENAI_API_KEY="ضع_مفتاحك_في_بيئة_الخادم"
uvicorn main:app --reload
```
على Windows استخدم إعداد متغير البيئة المناسب لنظامك.

## تنبيه
استخدام OpenAI API قد يترتب عليه رسوم مستقلة عن اشتراك ChatGPT. راجع الأسعار والحدود في حساب مزود الخدمة.
لا ترفع معلومات شخصية أو حساسة. نتائج الأداة مساعدة تعليمية وليست تقييماً رسمياً من Pearson.

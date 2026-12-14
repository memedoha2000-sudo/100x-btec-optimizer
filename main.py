import os
from typing import Any
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from openai import OpenAI

app = FastAPI(title="100x BTEC Optimizer")
client = None

class ReviewRequest(BaseModel):
    level: str = "Level 2 + Level 3"
    unit: str = ""
    title: str = ""
    brief: str = ""
    teacher_rules: str = ""
    criteria: list[dict[str, Any]] = Field(default_factory=list)
    sources: list[dict[str, Any]] = Field(default_factory=list)
    draft: str
    max_cycles: int = Field(default=3, ge=1, le=100)

@app.get("/health")
def health():
    return {"status": "ok", "service": "100x BTEC Optimizer"}

@app.get("/")
def home():
    return FileResponse("index.html")

@app.post("/api/review")
def review(req: ReviewRequest):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise HTTPException(status_code=503, detail="لم يتم إعداد مفتاح OpenAI API على الخادم بعد.")
    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    ai = OpenAI(api_key=api_key)

    criteria_text = "\n".join(
        f"{c.get('code','')}: {c.get('verb','')} — {c.get('text','')}"
        for c in req.criteria
    ) or "لم تتم إضافة معايير منفصلة."
    sources_text = "\n\n".join(
        f"المصدر: {s.get('name','')}\nالمرجع: {s.get('ref','')}\nالمحتوى:\n{s.get('text','')}"
        for s in req.sources
    ) or "لم تتم إضافة مصادر."
    current = req.draft
    reports = []
    cycles_done = 0

    system = (
        "أنت مساعد تعليمي لمهام Pearson BTEC IT. ساعد الطالب على فهم المهمة وتحسين عمله "
        "مع الحفاظ على صوته وفهمه. لا تخترع حقائق أو مراجع أو أرقام صفحات. استخدم المصادر "
        "المقدمة فقط، وصرّح عندما لا تكفي الأدلة. لا تضمن درجات Pass أو Merit أو Distinction "
        "ولا تساعد على إخفاء استخدام الذكاء الاصطناعي. قدّم ملاحظات وتعديلات تعليمية قابلة للتحقق."
    )
    for i in range(req.max_cycles):
        prompt = f"""
معلومات المهمة:
المستوى: {req.level}
الوحدة: {req.unit}
العنوان: {req.title}
Assignment Brief:
{req.brief}
تعليمات المدرس:
{req.teacher_rules}

المعايير:
{criteria_text}

المصادر التي حددها الطالب:
{sources_text}

المسودة الحالية:
{current}

نفّذ مراجعة رقم {i+1} من {req.max_cycles}.
أخرج:
1) ما الذي يطلبه المعيار فعلياً.
2) جدولاً نصياً بالنقاط المغطاة والناقصة والأدلة.
3) الأخطاء أو الادعاءات التي لا يدعمها مصدر.
4) تحسيناً مقترحاً للمسودة، دون اختلاق معلومات.
5) ما الذي تغيّر ولماذا.
إذا لم يوجد تحسين حقيقي، اذكر ذلك بوضوح ولا تغيّر النص لمجرد التغيير.
أعد في النهاية النسخة المنقحة كاملة تحت عنوان FINAL DRAFT.
"""
        try:
            response = ai.responses.create(
                model=model,
                input=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": prompt}
                ]
            )
            output = response.output_text
        except Exception as exc:
            raise HTTPException(status_code=502, detail=f"فشل اتصال نموذج AI: {str(exc)[:300]}")
        reports.append(f"===== دورة المراجعة {i+1} =====\n{output}")
        cycles_done += 1
        # Continue only if the model proposes a concrete next pass; stop safely otherwise.
        current = output
        if "لا يوجد تحسين حقيقي" in output or "لا توجد تحسينات جوهرية" in output:
            break

    return {"result": "\n\n".join(reports), "cycles_completed": cycles_done}

import os
import json
import urllib.request
import urllib.error
from typing import Any
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

app = FastAPI(title="100x BTEC Optimizer")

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
    return {"status": "ok", "service": "100x BTEC Optimizer", "provider": "Gemini"}

@app.get("/")
def home():
    return FileResponse("index.html")

def gemini_generate(api_key: str, model: str, system_text: str, user_text: str) -> str:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    payload = {
        "systemInstruction": {"parts": [{"text": system_text}]},
        "contents": [{"role": "user", "parts": [{"text": user_text}]}],
        "generationConfig": {"temperature": 0.35, "maxOutputTokens": 6000}
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url, data=data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as response:
            result = json.loads(response.read().decode("utf-8"))
        parts = result.get("candidates", [{}])[0].get("content", {}).get("parts", [])
        text = "\n".join(p.get("text", "") for p in parts if p.get("text"))
        if not text:
            raise ValueError("لم يرجع النموذج نصاً. تحقق من الحصة أو اسم النموذج.")
        return text
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", errors="replace")[:700]
        raise RuntimeError(f"Gemini API HTTP {e.code}: {detail}")
    except Exception as e:
        raise RuntimeError(str(e))

@app.post("/api/review")
def review(req: ReviewRequest):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise HTTPException(status_code=503, detail="لم تتم إضافة GEMINI_API_KEY إلى إعدادات الخادم.")
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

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
    system_text = (
        "أنت مساعد تعليمي لمهام Pearson BTEC IT. ساعد الطالب على فهم المهمة وتحسين عمله "
        "مع الحفاظ على صوته وفهمه. استخدم المصادر التي قدمها الطالب فقط عند طلب الاستناد إليها. "
        "لا تخترع حقائق أو مراجع أو أرقام صفحات. صرّح عندما لا تكفي الأدلة. "
        "لا تضمن درجات ولا تدّعِ أنك المقيّم الرسمي."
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
اعرض:
1. شرح المطلوب من المعايير.
2. ما تحقق وما ينقص.
3. الأدلة الموجودة في المصادر، وما لا تدعمه المصادر.
4. تحسينات محددة تساعد الطالب على تطوير عمله وفهمه.
5. نسخة منقحة كاملة إذا كانت هناك تحسينات حقيقية.
لا تكرر المراجعة دون سبب، ولا تضف معلومات غير موثقة.
إذا لم يوجد تحسين جوهري، اكتب حرفياً: لا يوجد تحسين حقيقي يستدعي دورة أخرى.
"""
        try:
            output = gemini_generate(api_key, model, system_text, prompt)
        except RuntimeError as exc:
            raise HTTPException(status_code=502, detail=str(exc))
        reports.append(f"===== دورة المراجعة {i+1} =====\n{output}")
        cycles_done += 1
        current = output
        if "لا يوجد تحسين حقيقي يستدعي دورة أخرى" in output:
            break

    return {"result": "\n\n".join(reports), "cycles_completed": cycles_done}

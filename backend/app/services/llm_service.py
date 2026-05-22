from app.core.config import settings
from app.utils.prompt_templates import SYSTEM_PROMPT, ANSWER_PROMPT

class LLMService:
    def __init__(self):
        self.enabled = bool(settings.openai_api_key)

    def answer(self, question: str, interpretation: str, retrieved: list[dict]) -> str:
        context = "\n\n".join(
            f"SOURCE: {d['source']} chunk {d['chunk']} score={d.get('score', 0):.3f}\n{d['text']}"
            for d in retrieved
        )
        if not self.enabled:
            return self._fallback_answer(question, interpretation, retrieved)
        from openai import OpenAI
        client = OpenAI(api_key=settings.openai_api_key,
    base_url=settings.openai_base_url,)
        prompt = ANSWER_PROMPT.format(question=question, interpretation=interpretation, context=context)
        resp = client.chat.completions.create(
            model=settings.openai_model,
            messages=[{"role":"system","content":SYSTEM_PROMPT},{"role":"user","content":prompt}],
            temperature=0.2,
        )
        return resp.choices[0].message.content or "No answer generated."

    def _fallback_answer(self, question: str, interpretation: str, retrieved: list[dict]) -> str:
        if not retrieved:
            return "I could not find relevant context. Upload SEG/Open Data notes, reports, PDFs, CSVs, or logs first."
        bullets = []
        for d in retrieved[:3]:
            text = d["text"][:500]
            bullets.append(f"- From {d['source']} chunk {d['chunk']}: {text}...")
        return (
            f"Validated interpretation: {interpretation}\n\n"
            "Evidence found:\n" + "\n".join(bullets) +
            "\n\nAssumption: I am using local extractive retrieval because OPENAI_API_KEY is not set. "
            "Next validation: Is this the correct dataset/workflow, or should I narrow to seismic, well logs, drilling, or maintenance?"
        )

llm_service = LLMService()

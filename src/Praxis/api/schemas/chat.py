"""
مخططات البيانات الخاصة بالمحادثة (Chat Schemas).
"""
from pydantic import BaseModel, Field
from typing import List, Optional

class ChatRequest(BaseModel):
    """نموذج الطلب المرسل من واجهة المستخدم إلى الوكيل."""
    message: str = Field(..., description="رسالة المستخدم أو استفساره", min_length=1)
    conversation_id: Optional[str] = Field(None, description="معرّف المحادثة الحالية (اختياري)")
    top_k: int = Field(4, description="عدد مقاطع RAG المراد استرجاعها", ge=1, le=8)

class SourceCitation(BaseModel):
    """نموذج لمصدر المعلومات المسترجع من نظام RAG."""
    source_name: str = Field(..., description="اسم الملف أو المستند المصدر")
    chunk_index: Optional[int] = Field(None, description="رقم المقطع داخل المستند")
    score: float = Field(..., description="درجة تشابه النتيجة (0-1)")

class ChatResponse(BaseModel):
    """نموذج الاستجابة التي يرسلها الخادم إلى واجهة المستخدم."""
    response_text: str = Field(..., description="الرد النصي المولد من قبل الوكيل")
    conversation_id: str = Field(..., description="معرّف المحادثة")
    sources: List[SourceCitation] = Field(default_factory=list, description="قائمة المصادر الموثقة")
    success: bool = Field(True, description="حالة نجاح العملية")
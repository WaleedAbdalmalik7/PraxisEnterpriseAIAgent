"""
مخططات البيانات الخاصة بسجل المحادثات (History Schemas).
"""
from pydantic import BaseModel, Field
from typing import List

class ConversationMeta(BaseModel):
    """معلومات موجزة عن محادثة واحدة للقائمة."""
    id: str = Field(..., description="معرّف المحادثة الفريد")
    title: str = Field(..., description="عنوان المحادثة")
    message_count: int = Field(..., description="عدد الرسائل في المحادثة")
    updated_at: str = Field(..., description="تاريخ آخر تحديث بصيغة ISO")

class ConversationListResponse(BaseModel):
    """نموذج استجابة قائمة المحادثات."""
    conversations: List[ConversationMeta] = Field(default_factory=list)
    success: bool = Field(True, description="حالة نجاح العملية")
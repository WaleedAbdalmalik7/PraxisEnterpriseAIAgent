"""
تصدير جميع مخططات البيانات (Schemas) من مجلد schemas.
"""
from .chat import ChatRequest, ChatResponse, SourceCitation
from .auth import UserLogin, UserRegister, TokenResponse, UserResponse
from .history import ConversationMeta, ConversationListResponse  # <-- تمت الإضافة

__all__ = [
    "ChatRequest",
    "ChatResponse",
    "SourceCitation",
    "UserLogin",
    "UserRegister",
    "TokenResponse",
    "UserResponse",
    "ConversationMeta",          # <-- تمت الإضافة
    "ConversationListResponse",  # <-- تمت الإضافة
]
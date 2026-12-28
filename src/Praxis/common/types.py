from __future__ import annotations

from typing import Any, TypeAlias

# معرّفات الكيانات (Entity Identifiers)
# استخدام TypeAlias يجعل النية واضحة: هذا ليس مجرد نص عادي، بل معرّف فريد
UserId: TypeAlias = str
TenantId: TypeAlias = str
ConversationId: TypeAlias = str
DocumentId: TypeAlias = str



# هياكل البيانات (Data Structures)
# قاموس البيانات الوصفية (Metadata) المستخدم في RAG وقاعدة البيانات
MetadataDict: TypeAlias = dict[str, Any]
# متجه التضمين (Embedding Vector) الناتج عن نماذج الذكاء الاصطناعي
EmbeddingVector: TypeAlias = list[float]
# نتيجة بحث RAG موحدة
RAGSearchResult: TypeAlias = dict[str, Any]


# أنواع الرسائل والوكلاء (Agent & Message Types)
# اسم الأداة أو الوكيل
AgentName: TypeAlias = str
ToolName: TypeAlias = str

# حالة تنفيذ الأداة
ToolExecutionStatus: TypeAlias = str 

# دوال مساعدة للتحقق من الأنواع 
def is_valid_uuid(value: str) -> bool:
    import re
    uuid_pattern = re.compile(
        r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$', 
        re.IGNORECASE
    )
    return bool(uuid_pattern.match(value))

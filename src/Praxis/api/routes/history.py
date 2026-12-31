from fastapi import APIRouter, Depends, HTTPException
from praxis.api.schemas import ConversationListResponse, ConversationMeta
from praxis.memory.postgres_store import PostgresConversationStore
from praxis.api.deps import get_current_user
from praxis.db.models import User

router = APIRouter()

@router.get(
    "/history/conversations",
    response_model=ConversationListResponse,
    summary="جلب قائمة محادثات المستخدم الحالي",
)
async def get_conversations(current_user: User = Depends(get_current_user)):
    """
    يجلب جميع المحادثات المرتبطة بالمستخدم الحالي ومؤسسته تلقائياً.
    لا حاجة لتمرير tenant_id أو user_id يدوياً، فهي مستخرجة من الـ Token بأمان.
    """
    try:
        # استخدام بيانات المستخدم المستخرجة من الـ Token
        store = PostgresConversationStore(
            tenant_id=current_user.tenant_id,
            user_id=current_user.id
        )
        metas = store.list_conversations()
        
        conv_list = [
            ConversationMeta(
                id=str(m.id),
                title=m.title,
                message_count=m.message_count,
                updated_at=m.updated_at.isoformat()
            ) for m in metas
        ]
        
        return ConversationListResponse(conversations=conv_list)
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"فشل في جلب سجل المحادثات: {str(e)}"
        )
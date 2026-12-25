from fastapi import APIRouter, HTTPException
from uuid import UUID
from praxis.api.schemas import ConversationListResponse, ConversationMeta
from praxis.memory.postgres_store import PostgresConversationStore

router = APIRouter()

@router.get(
    "/history/conversations",
    response_model=ConversationListResponse,
    summary="جلب قائمة محادثات مستخدم معين",
)

async def get_conversations(tenant_id: UUID, user_id: UUID):
    try:
        
        store = PostgresConversationStore(tenant_id=tenant_id,user_id=user_id)
        metas = store.list_conversations()
        
        conv_list=[
            ConversationMeta(
                id=m.id,
                title=m.title,
                message_count=m.message_count,
                updated_at=m.updated_at.isoformat()
            )for m in metas
        ]
        return ConversationListResponse(conversations=conv_list)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"فشل في جلب سجل المحادثات: {str(e)}"
        )
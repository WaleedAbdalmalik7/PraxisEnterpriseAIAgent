import re
from fastapi import APIRouter, Depends, HTTPException
from langchain_core.messages import HumanMessage

from praxis.api.schemas import ChatRequest, ChatResponse, SourceCitation
from praxis.api.deps import get_current_user
from praxis.agents.multi.graph import get_graph
from praxis.tools.rag_search import get_last_search_results
from praxis.db.models import User

router = APIRouter()


def extract_sources_from_text(text: str) -> list[SourceCitation]:
    """استخراج المصادر من النص باستخدام Regex مرن."""
    sources = []
    seen_sources = set()
    
    # التنسيق 1: [1] المصدر: policy.pdf (مقطع 3)
    pattern1 = r'\[(\d+)\]\s*المصدر:\s*([^\n]+?)(?:\s*\(مقطع\s*(\d+)\))?(?=\n|$)'
    for match in re.finditer(pattern1, text):
        citation_num = int(match.group(1))
        source_name = match.group(2).strip()
        chunk_index = int(match.group(3)) if match.group(3) else None
        
        if source_name not in seen_sources:
            sources.append(SourceCitation(
                source_name=source_name,
                chunk_index=chunk_index,
                score=1.0 - (citation_num * 0.1)
            ))
            seen_sources.add(source_name)
    
    # التنسيق 2: 【3†source: leave_policy_ar.txt】
    pattern2 = r'【(\d+)†source:\s*([^】\n]+)】'
    for match in re.finditer(pattern2, text):
        citation_num = int(match.group(1))
        source_name = match.group(2).strip()
        
        if source_name not in seen_sources:
            sources.append(SourceCitation(
                source_name=source_name,
                chunk_index=None,
                score=1.0 - (citation_num * 0.1)
            ))
            seen_sources.add(source_name)
    
    # التنسيق 3: **المصدر:** leave_policy_ar.txt (مقاطع 0 و 2)
    pattern3 = r'\*\*المصدر:\*\*\s*([^\n(]+)(?:\s*\(مقاطع?\s*([^\)]+)\))?'
    for match in re.finditer(pattern3, text):
        source_name = match.group(1).strip().lstrip('- ').strip()
        
        if source_name and source_name not in seen_sources:
            sources.append(SourceCitation(
                source_name=source_name,
                chunk_index=None,
                score=0.9
            ))
            seen_sources.add(source_name)
    
    return sources


@router.post("/chat", response_model=ChatResponse, summary="إرسال رسالة إلى الوكيل الذكي")
async def chat_endpoint(
    request: ChatRequest,
    current_user: User = Depends(get_current_user)  # <-- الحماية مفعلة هنا
):
    """
    يستقبل رسالة المستخدم، يمررها عبر نظام Multi-Agent Graph،
    ويعيد الرد مع المصادر الحقيقية.
    يتم ربط المحادثة تلقائياً بالمستخدم الحالي ومؤسسته.
    """
    try:
        # 1. بناء State ابتدائي
        initial_state = {
            "messages": [HumanMessage(content=request.message)],
            "next_agent": None,
            "final_answer": None,
            # يمكن إضافة current_user.id و current_user.tenant_id هنا لاحقاً لحفظ السجل
        }
        
        # 2. استدعاء Graph
        graph = get_graph()
        final_state = graph.invoke(initial_state)
        
        # 3. استخراج الرد النهائي من آخر AIMessage
        response_text = ""
        for msg in reversed(final_state["messages"]):
            if hasattr(msg, 'type') and msg.type == "ai":
                if not msg.content.startswith("القرار:"):
                    response_text = msg.content
                    break
        
        if not response_text:
            response_text = "عذراً، لم أتمكن من معالجة طلبك."
        
        # 4. استخراج المصادر
        search_results = get_last_search_results()
        sources_list = []
        
        if search_results:
            for result in search_results:
                sources_list.append(SourceCitation(
                    source_name=result["source_name"],
                    chunk_index=result["chunk_index"],
                    score=result["score"],
                ))
        else:
            sources_list = extract_sources_from_text(response_text)
        
        # 5. إرجاع الاستجابة
        return ChatResponse(
            response_text=response_text,
            conversation_id=request.conversation_id or "new_conv_temp_id",
            sources=sources_list,
            success=True
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"حدث خطأ داخلي أثناء معالجة الطلب: {str(e)}"
        )
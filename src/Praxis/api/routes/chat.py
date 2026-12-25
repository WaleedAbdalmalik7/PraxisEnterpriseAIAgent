import re
from fastapi import APIRouter, HTTPException
from praxis.api.schemas import ChatRequest, ChatResponse, SourceCitation
from praxis.agents.rag_agent import RAGAgent
from praxis.tools.rag_search import get_last_search_results

router = APIRouter()
agent = RAGAgent(verbose=False)


def extract_sources_from_text(text: str) -> list[SourceCitation]:
    """Fallback: استخراج المصادر من النص باستخدام Regex."""
    sources = []
    pattern = r'\[(\d+)\]\s*المصدر:\s*([^\n]+?)(?:\s*\(مقطع\s*(\d+)\))?(?=\n|$)'
    matches = re.finditer(pattern, text)
    
    for match in matches:
        citation_num = int(match.group(1))
        source_name = match.group(2).strip()
        chunk_index = int(match.group(3)) if match.group(3) else None
        
        sources.append(SourceCitation(
            source_name=source_name,
            chunk_index=chunk_index,
            score=1.0 - (citation_num * 0.1)  
        ))
    return sources


@router.post("/chat", response_model=ChatResponse, summary="إرسال رسالة إلى الوكيل الذكي")
async def chat_endpoint(request: ChatRequest):
    """
    يستقبل رسالة المستخدم، يعالجها عبر RAG Agent، ويعيد الرد مع المصادر الحقيقية.
    
    ملاحظة أمان: نستخدم ContextVar للوصول إلى نتائج البحث،
    مما يضمن عزل البيانات بين الطلبات المتزامنة.
    """
    try:
        response_text = agent.run(user_input=request.message)
        
        search_results = get_last_search_results()
        
        sources_list = []
        
        if search_results:
            for result in search_results:
                sources_list.append(SourceCitation(
                    source_name=result["source_name"],
                    chunk_index=result["chunk_index"],
                    score=result["score"],  # ← score حقيقي!
                ))
        else:
         
            sources_list = extract_sources_from_text(response_text)
        
   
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
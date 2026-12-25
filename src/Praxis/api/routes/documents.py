import shutil
from pathlib import Path
from fastapi import HTTPException,File,UploadFile,APIRouter,status
from pydantic import BaseModel, Field
from praxis.rag.document_loader import load_and_chunk
from praxis.rag.vector_store import VectorStore

router = APIRouter()

UPLOAD_DIR = Path("data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}
MAX_FILE_SIZE_MB = 10

class DocumentUploadResponse(BaseModel):
    """نموذج استجابة عملية رفع المستند."""
    filename: str = Field(..., description="اسم الملف المرفوع")
    file_size_bytes: int = Field(..., description="حجم الملف بالبايت")
    chunks_created: int = Field(..., description="عدد المقاطع التي تم إنشاؤها")
    success: bool = Field(True, description="حالة نجاح العملية")
    message: str = Field(..., description="رسالة توضيحية")

@router.post(
    "/documents/upload",
    response_model=DocumentUploadResponse,
    summary="رفع مستند جديد وإضافته إلى قاعدة المعرفة",
        )
async def upload_document(file:UploadFile=File(...)):
    file_path = Path(file.filename)
    if file_path.suffix.lower() not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"نوع الملف غير مدعوم. الأنواع المسموحة: {ALLOWED_EXTENSIONS}",
        )
    content = await file.read()
    file_size = len(content)
    if file_size > MAX_FILE_SIZE_MB * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"حجم الملف يتجاوز الحد المسموح ({MAX_FILE_SIZE_MB} ميجابايت)",
        )
    
    saved_path = UPLOAD_DIR / file.filename
    with open(saved_path,"wb") as buffer:
        buffer.write(content)
        
    try:
        chunks = load_and_chunk(saved_path)
        if not chunks:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="لم يتم استخراج أي محتوى من الملف. تأكد من أن الملف ليس فارغاً أو محمياً.",
            )
        store = VectorStore()
        store.add_chunks(chunks)

        return DocumentUploadResponse(
            filename=file.filename,
            file_size_bytes=file_size,
            chunks_created=len(chunks),
            success=True,
            message=f"تم رفع ومعالجة الملف بنجاح. تم إنشاء {len(chunks)} مقطع.",
        )
    except HTTPException:
        # إذا كان الخطأ من نوع HTTPException، نعيد رفعه كما هو
        raise
    except Exception as e:
        # أي خطأ آخر نعتبره خطأً داخلياً
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"فشل في معالجة الملف: {str(e)}",
        )
        
            
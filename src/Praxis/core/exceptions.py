class PraxisError(Exception):
    def __init__(self, message: str, code: str = "UNKNOWN_ERROR"):
        self.message = message
        self.code = code
        super().__init__(self.message)


class AuthenticationError(PraxisError):
    def __init__(self, message: str = "المصادقة فشلت"):
        super().__init__(message, code="AUTHENTICATION_ERROR")


class InvalidCredentialsError(AuthenticationError):
    """بيانات الدخول غير صحيحة."""
    
    def __init__(self, message: str = "اسم المستخدم أو كلمة المرور غير صحيحة"):
        super().__init__(message, code="INVALID_CREDENTIALS")


class TokenExpiredError(AuthenticationError):
    """انتهت صلاحية الـ Token."""
    
    def __init__(self, message: str = "انتهت صلاحية الجلسة، يرجى تسجيل الدخول مرة أخرى"):
        super().__init__(message, code="TOKEN_EXPIRED")


class InvalidTokenError(AuthenticationError):
    """الـ Token غير صالح."""
    
    def __init__(self, message: str = "الرمز غير صالح"):
        super().__init__(message, code="INVALID_TOKEN")

class AuthorizationError(PraxisError):
    """خطأ في الصلاحيات."""
    
    def __init__(self, message: str = "ليس لديك صلاحية لتنفيذ هذا الإجراء"):
        super().__init__(message, code="AUTHORIZATION_ERROR")


class ResourceNotFoundError(PraxisError):
    """المورد المطلوب غير موجود."""
    
    def __init__(self, resource: str, identifier: str):
        message = f"{resource} بالمعرّف {identifier} غير موجود"
        super().__init__(message, code="RESOURCE_NOT_FOUND")



class DatabaseError(PraxisError):
    """خطأ في قاعدة البيانات."""
    
    def __init__(self, message: str = "حدث خطأ في قاعدة البيانات"):
        super().__init__(message, code="DATABASE_ERROR")


class UniqueConstraintError(DatabaseError):
    """انتهاك قيد التفرد (مثل: اسم مستخدم مكرر)."""
    
    def __init__(self, field: str):
        message = f"{field} موجود مسبقاً"
        super().__init__(message, code="UNIQUE_CONSTRAINT_ERROR")


class RAGError(PraxisError):
    """خطأ في نظام RAG."""
    
    def __init__(self, message: str = "حدث خطأ في البحث"):
        super().__init__(message, code="RAG_ERROR")


class DocumentNotFoundError(RAGError):
    """المستند المطلوب غير موجود."""
    
    def __init__(self, document_name: str):
        message = f"المستند {document_name} غير موجود"
        super().__init__(message, code="DOCUMENT_NOT_FOUND")


class EmbeddingError(RAGError):
    """خطأ في تضمين النص."""
    
    def __init__(self, message: str = "فشل في تضمين النص"):
        super().__init__(message, code="EMBEDDING_ERROR")


# ---------------------------------------------------------------------------
# أخطاء الأدوات (Tool Errors)
# ---------------------------------------------------------------------------

class ToolError(PraxisError):
    """خطأ في تنفيذ أداة."""
    
    def __init__(self, tool_name: str, message: str):
        full_message = f"خطأ في الأداة {tool_name}: {message}"
        super().__init__(full_message, code="TOOL_ERROR")


class ToolNotFoundError(ToolError):
    """الأداة المطلوبة غير موجودة."""
    
    def __init__(self, tool_name: str):
        super().__init__(tool_name, f"الأداة {tool_name} غير موجودة")

class ValidationError(PraxisError):
    """خطأ في التحقق من المدخلات."""
    
    def __init__(self, field: str, message: str):
        full_message = f"خطأ في الحقل {field}: {message}"
        super().__init__(full_message, code="VALIDATION_ERROR")
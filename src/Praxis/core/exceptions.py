"""
استثناءات مخصصة لنظام Praxis.
تم تصحيح سلسلة الوراثة لضمان مرور متغير 'code' بشكل صحيح.
"""

class PraxisError(Exception):
    """الاستثناء الأساسي لكل أخطاء Praxis."""
    def __init__(self, message: str, code: str = "UNKNOWN_ERROR"):
        self.message = message
        self.code = code
        super().__init__(self.message)


# ---------------------------------------------------------------------------
# أخطاء المصادقة (Authentication Errors)
# ---------------------------------------------------------------------------

class AuthenticationError(PraxisError):
    """خطأ في المصادقة (تسجيل الدخول)."""
    def __init__(self, message: str = "المصادقة فشلت", code: str = "AUTHENTICATION_ERROR"):
        super().__init__(message, code)


class InvalidCredentialsError(AuthenticationError):
    """بيانات الدخول غير صحيحة."""
    def __init__(self, message: str = "البريد الإلكتروني أو كلمة المرور غير صحيحة"):
        # الآن نمرر code بشكل صحيح إلى الأب
        super().__init__(message, code="INVALID_CREDENTIALS")


class TokenExpiredError(AuthenticationError):
    """انتهت صلاحية الـ Token."""
    def __init__(self, message: str = "انتهت صلاحية الجلسة، يرجى تسجيل الدخول مرة أخرى"):
        super().__init__(message, code="TOKEN_EXPIRED")


class InvalidTokenError(AuthenticationError):
    """الـ Token غير صالح."""
    def __init__(self, message: str = "الرمز غير صالح"):
        super().__init__(message, code="INVALID_TOKEN")


# ---------------------------------------------------------------------------
# أخطاء الصلاحيات والموارد (Authorization & Resource Errors)
# ---------------------------------------------------------------------------

class AuthorizationError(PraxisError):
    """خطأ في الصلاحيات."""
    def __init__(self, message: str = "ليس لديك صلاحية لتنفيذ هذا الإجراء", code: str = "AUTHORIZATION_ERROR"):
        super().__init__(message, code)


class ResourceNotFoundError(PraxisError):
    """المورد المطلوب غير موجود."""
    def __init__(self, resource: str, identifier: str):
        message = f"{resource} بالمعرّف {identifier} غير موجود"
        super().__init__(message, code="RESOURCE_NOT_FOUND")


# ---------------------------------------------------------------------------
# أخطاء قاعدة البيانات (Database Errors)
# ---------------------------------------------------------------------------

class DatabaseError(PraxisError):
    """خطأ في قاعدة البيانات."""
    def __init__(self, message: str = "حدث خطأ في قاعدة البيانات", code: str = "DATABASE_ERROR"):
        super().__init__(message, code)


class UniqueConstraintError(DatabaseError):
    """انتهاك قيد التفرد (مثل: بريد إلكتروني مكرر)."""
    def __init__(self, field: str):
        message = f"{field} مستخدم مسبقاً"
        super().__init__(message, code="UNIQUE_CONSTRAINT_ERROR")
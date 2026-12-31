from pydantic import BaseModel, Field

class UserLogin(BaseModel):
    """بيانات تسجيل الدخول."""
    email: str = Field(..., description="البريد الإلكتروني المسجل") # <-- تغيير من username إلى email
    password: str = Field(..., description="كلمة المرور", min_length=6)

class UserRegister(BaseModel):
    """بيانات التسجيل لمؤسسة ومستخدم جديدين."""
    full_name: str = Field(..., description="الاسم الكامل للمستخدم", min_length=3) # <-- تغيير من username إلى full_name
    email: str = Field(..., description="البريد الإلكتروني")
    password: str = Field(..., description="كلمة المرور", min_length=6)
    tenant_name: str = Field(..., description="اسم المؤسسة أو الشركة", min_length=3)

class TokenResponse(BaseModel):
    """استجابة تحتوي على رمز JWT وبيانات المستخدم الأساسية."""
    access_token: str
    token_type: str = "bearer"
    user_id: str
    full_name: str # <-- تغيير من username إلى full_name
    tenant_id: str | None = None

class UserResponse(BaseModel):
    """استجابة تحتوي على معلومات المستخدم الحالي."""
    id: str
    full_name: str # <-- تغيير من username إلى full_name
    email: str
    tenant_id: str
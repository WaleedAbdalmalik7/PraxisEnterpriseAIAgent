from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from praxis.api.routes import chat, documents,history,auth
app = FastAPI(
    title="Praxis Enterprise AI Agent API",
    description="وكيل الذكاء الاصطناعي الذكي",
    version="1.0.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:8000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    
)
app.include_router(auth.router, prefix="/api/v1", tags=["Authentication"])
app.include_router(chat.router,prefix="/api/v1",tags=["Chat"])
app.include_router(documents.router,prefix="/api/v1",tags=["Documents"])
app.include_router(history.router, prefix="/api/v1", tags=["History"])
@app.get("/health", tags=["System"])
async def health_check():
    return {"status": "healthy", "message": "Praxis API is running successfully"}
@app.get("/", include_in_schema=False)
async def root():
    return {"message": "مرحباً بك في Praxis API. انتقل إلى /docs للتوثيق."}
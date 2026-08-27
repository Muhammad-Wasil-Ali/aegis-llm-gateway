from fastapi import FastAPI
from app.routes.groq_route import router as groq_router
from app.routes.chat_route import router as chat_route
app=FastAPI()

app.include_router(router=groq_router,prefix="/api/v1")
app.include_router(router=chat_route,prefix="/api/v1")

@app.get("/")
def check_health():
    return {"health":"100%","message":"Server is Healthy"}
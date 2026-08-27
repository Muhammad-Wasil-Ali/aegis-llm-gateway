from fastapi import APIRouter
from app.providers.groq_provider import call_groq
from app.models.schemas import ChatRequestSchema,ChatResponseSchema
import time
router=APIRouter()


@router.post("/chat",response_model=ChatResponseSchema)

async def chat_completions(user_request:ChatRequestSchema):
    message_list=[msg.model_dump() for msg in user_request.messages]
    print(message_list)
    start=time.time()
    response=await call_groq(user_request.model,message_list)
    end=time.time()
    choices=[{"index":choice.index,"message":choice.message.model_dump(),"finish_reason":choice.finish_reason} for choice in response.choices]
    
    latency=end-start
    print(f"latency : {latency:.3f}s")
    
    
    return {
        "id":response.id,
        "model":response.model,
        "choices":choices,
        "usage":{
            "prompt_tokens":response.usage.prompt_tokens,
            "completion_tokens":response.usage.completion_tokens,
            "total_tokens":response.usage.total_tokens
        }
    }
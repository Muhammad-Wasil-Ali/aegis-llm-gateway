from fastapi import APIRouter,HTTPException,Header
from app.core.fallback import call_with_fallback
from app.providers.groq_provider import call_groq
from app.providers.openrouter_provider import call_openrouter
from app.models.schemas import ChatRequestSchema,ChatResponseSchema
from app.core.semantic_cache import save_to_cache,check_cache
from app.core.token_budget import count_tokens,truncate_messages,limit_message_count
from app.core.model_router import route_model
from app.core.rate_limiter import is_rate_limit
from app.core.request_queue import run_with_concurrency_limit
from app.metrics.metrics import record_request,record_error,record_rate_limited,get_summary
import time
import asyncio
import json
router=APIRouter()

MAX_MESSAGES = 20
MAX_TOKENS = 2000

@router.post("/chat_route",response_model=ChatResponseSchema)
async def chat_route(user_request:ChatRequestSchema,x_api_key:str=Header(default="anonymous")):
    
    # converting pydantic messages in to dictinaty
    check_rate_limit=await asyncio.to_thread( is_rate_limit,x_api_key)
    if check_rate_limit:
        record_rate_limited()
        raise HTTPException(status_code=429,detail="Too Many request")
    
    message_list=[msg.model_dump() for msg in user_request.messages]
    
    message_list=limit_message_count(message_list,MAX_MESSAGES)
    if count_tokens(message_list)>MAX_TOKENS:
        raise HTTPException(status_code=400,detail="Token shoudl be less than 2000")
    
    start=time.time()
    if len(message_list)==1:
        
        cached=await asyncio.to_thread( check_cache,message_list[-1]["content"])
    
        if cached:
            end=time.time()
            record_request(end-start,True,0)
            print(f"latency with cache : {end-start}")
            return json.loads(cached)
    # model routing
    choose_model=route_model(message_list[-1]['content'])
    
    try:
    
        fallback_model_list=[(call_groq,choose_model,"groq"),(call_openrouter,"openai/gpt-oss-20b:free","openrouter")]
    
        response=await call_with_fallback(fallback_model_list,message_list)
    
    # extrcat choices
    
        choices =[{"index":choice.index,"message":choice.message.model_dump(),"finish_reason":choice.finish_reason} for choice in response.choices]
    
        # extracting usage 
        usage={"prompt_tokens":response.usage.prompt_tokens,"total_tokens":response.usage.total_tokens,"completion_tokens":response.usage.completion_tokens}
    
        final_response={
        "id":response.id,
        "model":response.model,
        "choices":choices,
        "usage":usage
    }
    
        if len(message_list)==1:
            await asyncio.to_thread( save_to_cache,message_list[-1]['content'],json.dumps(final_response))
    
        end_with_llm=time.time()
        record_request(end_with_llm-start,False,response.usage.total_tokens)
        print(f"latency with llm call : {end_with_llm-start}")
    
        return final_response
    except Exception as e:
        record_error()
        
        raise
    
@router.get("/metrics")
def get_metrics():
    return get_summary()
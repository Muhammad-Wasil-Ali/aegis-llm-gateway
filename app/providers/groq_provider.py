from groq import AsyncGroq
from groq import APIConnectionError,APITimeoutError,InternalServerError,RateLimitError
from app.config import settings
from app.core.retry import retry_with_backoff
from tenacity import retry,stop_after_attempt,wait_exponential,retry_if_exception_type
import asyncio


client=AsyncGroq(api_key=settings.GROQ_API_KEY)

@retry(stop=stop_after_attempt(3),wait=wait_exponential(multiplier=1,min=1,max=5),reraise=True, retry=retry_if_exception_type((APITimeoutError,APIConnectionError,InternalServerError,RateLimitError,asyncio.TimeoutError)))
async def call_groq(model_name:str,messages:list):
    print("Call")
    response=await asyncio.wait_for(client.chat.completions.create(messages=messages,model=model_name),timeout=10)
    
    return response


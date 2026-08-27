from openai import AsyncOpenAI,APIConnectionError,APITimeoutError,InternalServerError,RateLimitError
from app.config import settings
from tenacity import retry_if_exception_type,retry,stop_after_attempt,wait_exponential
import asyncio
client=AsyncOpenAI(base_url="https://openrouter.ai/api/v1",api_key=settings.OPENROUTER_API_KEY)

@retry(stop=stop_after_attempt(3),wait=wait_exponential(multiplier=1,min=1,max=5),reraise=True,retry=retry_if_exception_type((asyncio.TimeoutError,APIConnectionError,APITimeoutError,InternalServerError,RateLimitError)))
async def call_openrouter(model_name,messages):
    print("Calling open router")
    response=await asyncio.wait_for(client.chat.completions.create(model=model_name,messages=messages),timeout=10)
    
    return response





if __name__=="__main__":
    
        result= asyncio.run( call_openrouter("openai/gpt-oss-20b:free",[{"role":"user","content":"Hello how are you?"}]))
    
        print(result)
    
   
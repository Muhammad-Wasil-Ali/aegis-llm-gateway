from groq import APIConnectionError as GroqAPIConnectionError,APITimeoutError as GroqAPITimeoutError,InternalServerError as GroqInternalServerError,RateLimitError as GroqRateLimitError
from openai import APIConnectionError,APITimeoutError,RateLimitError,InternalServerError
import asyncio
from app.core.circuit_breaker import is_open,record_failure,record_success

async def call_with_fallback(providers:list,messages:list):
    
    for provider in providers:
        func,model_name,provider_name=provider
        
        if is_open(provider_name):
            continue
            
        try:
            response=await func(model_name,messages)
            record_success(provider_name)
            return response
        except (APITimeoutError,APIConnectionError,InternalServerError,RateLimitError,asyncio.TimeoutError,GroqAPIConnectionError,GroqAPITimeoutError,GroqInternalServerError,GroqRateLimitError) as e:
            record_failure(provider_name)
            print(f"{provider} failed")
    raise Exception("All providers failed")
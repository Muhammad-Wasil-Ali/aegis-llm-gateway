import asyncio
from groq import APIConnectionError, APITimeoutError, RateLimitError, InternalServerError


async def retry_with_backoff(func, *args, max_attempts=3, **kwargs):
  
    for attempt in range(max_attempts):
        try:
            
            response = await asyncio.wait_for(func(*args, **kwargs),timeout=2)
            return response
        except (APIConnectionError, APITimeoutError, RateLimitError, InternalServerError,asyncio.TimeoutError) as e:
            print(f"Attempt {attempt + 1} failed with retryable error: {e}")
            if attempt == max_attempts - 1:
                raise
            wait_time = 2 ** attempt
            print(f"Waiting {wait_time}s before retry...")
            await asyncio.sleep(wait_time)
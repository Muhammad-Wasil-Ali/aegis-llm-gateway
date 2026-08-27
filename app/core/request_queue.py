import asyncio
from fastapi import HTTPException

MAX_CONCURRENT = 5       # ek waqt mein max 5 requests process hongi
MAX_QUEUE_SIZE = 20      # agar 20 se zyada wait kar rahi hon, reject karo

semaphore = asyncio.Semaphore(MAX_CONCURRENT)
current_queue_count = 0  # kitni requests abhi wait/process kar rahi hain


async def run_with_concurrency_limit(coro):
    global current_queue_count

    if current_queue_count >= MAX_QUEUE_SIZE:
        raise HTTPException(status_code=503, detail="Server too busy, please try again shortly.")

    current_queue_count += 1
    try:
        async with semaphore:
            result = await coro
        return result
    finally:
        current_queue_count -= 1
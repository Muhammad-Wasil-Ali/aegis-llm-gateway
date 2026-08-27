import redis

r=redis.Redis(host="localhost",port=6379,decode_responses=True)

RATE_LIMIT = 10     
WINDOW_SECONDS = 60 
def is_rate_limit(client_id:str)->bool:
    
    key=f"rate_limit:{client_id}"
    
    new_count=r.incr(key)
    
    if new_count==1:
        r.expire(key,WINDOW_SECONDS)
    
    print(f"Request count from {r.get(key)} : {new_count}")
    if new_count>RATE_LIMIT:
        return True
    
    return False
    
if __name__ == "__main__":
    r.delete("rate_limit:test_user")  # fresh state se shuru karo

    for i in range(12):
        blocked = is_rate_limit("test_user")
        print(f"Request {i+1}: {'BLOCKED' if blocked else 'allowed'}")
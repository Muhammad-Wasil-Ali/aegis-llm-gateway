import time
from app.redis.redis import r
# establishing connection 

# r=redis.Redis(host="localhost",port=6379,decode_responses=True)



circuit={}

FAILURE_THRESHOLD=3
COOLDOWN=30


def is_open(provider_name):
    
    key=f"Circuit:{provider_name}"
    
    if not r.exists(key):
        return False
    
    if r.hget(key,"state")=="closed" or r.hget(key,"state")=="half_open":
        return False
    
        
    last_failure_time=float(r.hget(key,"last_failure_time"))
  
    current_time=time.time()
    total_cooldown_time=current_time-last_failure_time
    
    if total_cooldown_time>COOLDOWN:
        r.hset(key,"state","half_open")
        return False
    
    return True
    
    
    

def record_success(provider_name):
    
    key=f"Circuit:{provider_name}"
    
    if not r.exists(key):
        r.hset(key,mapping={"state":"closed","failure_count":0,"last_failure_time":""})
        
        return
    
    r.hset(key,mapping={"state":"closed","failure_count":0,"last_failure_time":""})
   
    if r.hget(key,"state")=="closed":
        print(f"Circuit for {provider_name} is closed")

def record_failure(provider_name):
    
    key=f"Circuit:{provider_name}"
    
    if not r.exists(key):
        r.hset(key,mapping={"state":"closed","failure_count":0,"last_failure_time":""})
    
    new_count=r.hincrby(key,"failure_count",1)
    
    r.hset(key,"last_failure_time",time.time())
    
    if new_count >=FAILURE_THRESHOLD:
        r.hset(key,"state","open")
        print(f"Circuit for {provider_name} is now open")
   
        
        
if __name__ == "__main__":
    print("=== Test 1: Trigger failures until circuit opens ===")
    # record_failure("groq")
    # print(is_open("groq"))  

    # record_failure("groq")
    # print(is_open("groq")) 

    # record_failure("groq")
    # print(is_open("groq")) 
    # print(r.hgetall("Circuit:groq"))

    # print("\n=== Test 2: Still within cooldown ===")
    # print(is_open("groq"))  

    # print(is_open("groq")) 

    # print(is_open("groq")) 
    print(r.hgetall("Circuit:groq"))
    
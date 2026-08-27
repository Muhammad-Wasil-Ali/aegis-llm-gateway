import numpy as np
metrics = {
    "total_requests": 0,
    "cache_hits": 0,
    "cache_misses": 0,
    "rate_limited": 0,
    "errors": 0,
    "total_tokens": 0,
    "latencies": []   # har request ka time, percentile nikalne ke liye
}

def record_request(latency:float,cache_hit:bool,tokens:int=0):
    
    metrics["total_requests"]+=1
    metrics['latencies'].append(latency)
    
    if cache_hit:
        metrics['cache_hits']+=1
    else:
        metrics['cache_misses']+=1
    
    metrics['total_tokens']+=tokens
    
def record_rate_limited():
    metrics['rate_limited']+=1
def record_error():
    metrics['errors']+=1


def get_summary():
    
    if len(metrics['latencies'])==0:
        p50,p95,p99=0,0,0
    else:
        p50=np.percentile(metrics['latencies'],50)
        p95=np.percentile(metrics['latencies'],95)
        p99=np.percentile(metrics['latencies'],99)
        
    total_cache_checks=metrics['cache_hits']+metrics['cache_misses']
    
    cache_hit_rate=(metrics['cache_hits']/total_cache_checks*100) if total_cache_checks >0 else 0
    
    return {
        "total_requests": metrics["total_requests"],
        "cache_hit_rate_percent": round(cache_hit_rate, 2),
        "cache_hits": metrics["cache_hits"],
        "cache_misses": metrics["cache_misses"],
        "rate_limited": metrics["rate_limited"],
        "errors": metrics["errors"],
        "total_tokens_used": metrics["total_tokens"],
        "latency_p50_ms": round(p50 * 1000, 2),
        "latency_p95_ms": round(p95 * 1000, 2),
        "latency_p99_ms": round(p99 * 1000, 2),
    }
from redis.commands.search.field import TextField,VectorField
from redis.commands.search.index_definition import IndexDefinition,IndexType
from redis.commands.search.query import Query
import redis
from app.core.embeddings import get_embeddings
import numpy as np
import uuid
r = redis.Redis(host="localhost", port=6379, decode_responses=False)

schema=(TextField("query_text"),TextField("response"),VectorField("embedding","HNSW",{"TYPE":"FLOAT32","DIM":768,"DISTANCE_METRIC":"COSINE"}))


try:
    r.ft("cache_index").create_index(fields=schema,definition=IndexDefinition(prefix=["cache:"],index_type=IndexType.HASH))
    print("Index created")
except Exception as e:
    print("Index might be already existed",e)
    

def generate_id():
    return uuid.uuid4()

def save_to_cache(query:str,response:str):
    key=f"cache:{generate_id()}"
    query_embeddings=get_embeddings(query)
    
    vector = np.array(query_embeddings,dtype=np.float32).tobytes()
    
    r.hset(key,mapping={"query_text":query,"response":response,"embedding":vector})
    
    print("Data saved into cache succesfully")
    
def check_cache(query:str):
    embedding=get_embeddings(query)
    vector=np.array(embedding,dtype=np.float32).tobytes()
    
    q=Query("*=>[KNN 1 @embedding $vec as score]").sort_by("score").return_fields("query_text","response","score").dialect(2)
    
    result=r.ft("cache_index").search(q,query_params={"vec":vector})
    if len(result.docs)==0:
            return None
    print(f"Docs found")
    similarity_score=1-float(result.docs[0].score)
    
    
    if similarity_score>=0.95:
        return result.docs[0].response
    else:
        return None
    
    
# save_to_cache("what is the capital of pakistan","the capital of pakistan is islamabad")



    

    
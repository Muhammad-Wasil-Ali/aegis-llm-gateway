from google import genai
from google.genai import types
from app.config import settings
client=genai.Client(api_key=settings.GEMINI_API_KEY)



def get_embeddings(text:str):
    response=client.models.embed_content(model="models/gemini-embedding-001",contents=text,config=types.EmbedContentConfig(output_dimensionality=768))
    
    return response.embeddings[0].values
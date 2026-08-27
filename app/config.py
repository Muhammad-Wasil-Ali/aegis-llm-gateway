from dotenv import load_dotenv
import os
load_dotenv()


class Settings:
    GROQ_API_KEY=os.getenv("GROQ_API_KEY")
    OPENROUTER_API_KEY=os.getenv("OPENROUTER_API_KEY")
    GEMINI_API_KEY=os.getenv("GEMINI_API_KEY")
    
settings=Settings()


if __name__=="__main__":
    print(settings.GROQ_API_KEY)
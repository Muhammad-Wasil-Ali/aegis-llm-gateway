from pydantic import BaseModel,Field

# ****************** CHat request Schema *******************
class MessageSchema(BaseModel):
    role:str
    content:str

class ChatRequestSchema(BaseModel):
    model:str
    messages:list[MessageSchema]


# ****************** Chat Response Schema **********************
class ChoiceListSchema(BaseModel):
    index:int
    message:MessageSchema
    finish_reason:str

class UsageSchema(BaseModel):
    prompt_tokens:int
    completion_tokens:int
    total_tokens:int
class ChatResponseSchema(BaseModel):
    id:str
    model:str
    choices:list[ChoiceListSchema]
    usage:UsageSchema
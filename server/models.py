from pydantic import BaseModel, Field

class AudioData(BaseModel):
    UserId: str = Field(..., alias='UserId')
    AudioChunk: str = Field(..., alias='AudioChunk')
    Timestamp: int = Field(..., alias='Timestamp')
    
class StatusRequest(BaseModel):
    UserId: str = Field(..., alias='UserId')
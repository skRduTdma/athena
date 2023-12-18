from pydantic import BaseModel, Field

class AudioData(BaseModel):
    UserId: str = Field(..., alias='UserId')
    AudioChunk: str = Field(..., alias='AudioChunk')
    Timestamp: int = Field(..., alias='Timestamp')
    
class StatusRequest(BaseModel):
    UserId: str = Field(..., alias='UserId')
    
class RecommendationRequest(BaseModel):
    UserId: str
    
class RecommendationResponse(BaseModel):
    option0: str
    option1: str
    option2: str
from pydantic import BaseModel, Field
from typing import List

class UserCreateRequest(BaseModel):

    name : str= Field(..., example = "Rishi, Koppisetti" )
    knows: List[str] = Field(default_factory=list, example = ["fastapi", "fpga design"])
    wants: List[str] = Field(default_factory=list, example=["LLMs", "distributed systems"])


class UserResponse(BaseModel):
    user_id: str
    name: str
    knows: List[str]
    wants: List[str]
    
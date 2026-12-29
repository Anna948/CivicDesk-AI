from pydantic import BaseModel, Field
from typing import Literal, Optional

Category = Literal['Roads & Infrastructure','Waste Management','Water & Drainage','Electricity & Lighting','Public Safety','Environment','Public Facilities','Other']
Urgency = Literal['Low','Medium','High','Critical']
Status = Literal['Needs review','Acknowledged','In progress','Resolved']

class AnalyzeRequest(BaseModel):
    description: str = Field(min_length=12, max_length=5000)
    location: str = Field(min_length=2, max_length=250)
    reporter_name: Optional[str] = Field(default=None, max_length=100)

class StatusUpdate(BaseModel):
    status: Status

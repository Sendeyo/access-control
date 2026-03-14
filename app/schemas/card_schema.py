from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional

class CardSchema(BaseModel):
    type: Optional[str] = Field(None, description="Type of the card e.g., CUSTOMER, ADMIN, STAFF")
    active: Optional[bool] = Field(None, description="Whether the card is active")
    holder: Optional[str] = Field(None, description="Card holder's name")
    state: Optional[str] = Field(None, description="State of the card e.g., new, assigned, revoked")
    # scans: Optional[int] = Field(None, description="Number of scans")

    class Config:
        orm_mode = True

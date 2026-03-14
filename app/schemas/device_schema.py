from pydantic import BaseModel
from typing import Optional

class DeviceSchema(BaseModel):
    name : str
    mac_address : Optional[str] =None 
    ip_address : Optional[str] =None 
    description : str
    active : bool
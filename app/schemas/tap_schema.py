from pydantic import BaseModel


class TapRequest(BaseModel):
    device : str
    card : str
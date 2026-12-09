from pydantic import BaseModel
from typing import Optional
from datetime import date

class PlataformaSchema(BaseModel):
    id: int = 1
    nome: str = "Nintendo Switch"
    data_lancamento: Optional[date] = date(2017, 3, 3)
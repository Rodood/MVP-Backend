from datetime import datetime, date
from typing import Optional

def formatar_data_iso(valor: Optional[date | datetime]) -> Optional[str]:
    if valor is None:
        return None
    if isinstance(valor, datetime):
        return valor.date().isoformat()
    return valor.isoformat()
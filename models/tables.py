from dataclasses import dataclass
from typing import Optional


@dataclass
class DiningTable:
    """Простая модель столика для мини-системы бронирования.

    Поля:
    - id: идентификатор столика
    - number: номер столика
    - seats: количество мест
    - status: статус столика
    """

    id: Optional[int]
    number: int
    seats: int
    status: str = "available"

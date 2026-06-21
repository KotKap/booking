from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Booking:
    """Простая модель бронирования для мини-системы ресторана.

    Поля:
    - id: идентификатор бронирования
    - user_id: ссылка на пользователя, сделавшего бронь
    - table_id: ссылка на столика, который забронирован
    - start_time: время начала бронирования
    - end_time: время окончания бронирования
    - status: статус бронирования
    """

    id: Optional[int]
    user_id: int
    table_id: int
    start_time: datetime
    end_time: datetime
    status: str = "pending"

from dataclasses import dataclass
from typing import Optional


@dataclass
class User:
    """Простая модель пользователя для мини-системы бронирования.

    Поля:
    - id: идентификатор пользователя
    - email: адрес электронной почты
    - first_name: имя
    - last_name: фамилия
    """

    id: Optional[int]
    email: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None


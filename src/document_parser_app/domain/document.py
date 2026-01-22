from datetime import datetime
from typing import Any

from beanie import Document
from pydantic import Field


class Document(Document):
    """
    Доменная сущность документа.
    Представляет собой запись о загруженном и обработанном файле.
    """
    filename: str = Field(..., description='Имя оригинального загруженного файла')
    content: dict[str, Any] = Field(..., description='Результат парсинга документа')
    created_at: datetime = Field(default_factory=datetime.utcnow, description='Дата и время создания записи (UTC)')

    class Settings:
        name = 'documents' # Имя коллекции в MongoDB

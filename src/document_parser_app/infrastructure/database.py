from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie

from document_parser_app.domain.document import Document
from document_parser_app.infrastructure import config


class Database:
    _initialized: bool = False

    @classmethod
    async def init(cls):
        """
        Инициализация подключения к базе данных MongoDB и ODM Beanie.
        """
        if cls._initialized:
            return

        # Создаем клиент Motor
        client = AsyncIOMotorClient(config.MONGO_URI)
        # Инициализируем Beanie с заданными моделями документов
        await init_beanie(database=client.get_default_database(), document_models=[Document])
        
        cls._initialized = True


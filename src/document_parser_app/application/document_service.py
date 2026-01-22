from typing import BinaryIO

from document_parser_app.domain.document import Document
from document_parser_app.domain.base_document_parser import BaseDocumentParser


class DocumentService:
    """
    Сервис приложения для работы с документами.
    Оркестрирует процесс загрузки, парсинга и сохранения документов.
    """

    def __init__(self, document_parser: BaseDocumentParser):
        self._document_parser = document_parser

    async def process_document(self, file_stream: BinaryIO, filename: str) -> Document:
        """
        Обрабатывает загруженный файл:
        1. Парсит содержимое.
        2. Создает запись в БД.
        """
        # Парсинг файла
        content = self._document_parser.parse(file_stream, filename)
        
        # Создание сущности документа
        document = Document(
            filename=filename,
            content=content
        )
        # Сохранение в БД
        await document.insert()
        
        return document

    async def get_recent_documents(self, limit: int = 10) -> list[Document]:
        """
        Получает список последних обработанных документов.
        """
        return await Document.find_all().sort(-Document.created_at).limit(limit).to_list()

    async def delete_document(self, document_id: str) -> bool:
        """
        Удаляет документ по ID.
        """
        document = await Document.get(document_id)
        if document is not None:
            await document.delete()
            return True
        return False
    
    async def get_document(self, document_id: str) -> Document | None:
        """
        Получает документ по ID.
        """
        return await Document.get(document_id)

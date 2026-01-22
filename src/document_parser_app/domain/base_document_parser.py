from abc import ABC, abstractmethod
from typing import BinaryIO, Any


class BaseDocumentParser(ABC):
    """
    Абстрактный базовый класс для парсера документов.
    Определяет интерфейс, который должны реализовать адаптеры парсеров.
    """

    @abstractmethod
    def parse(self, file_stream: BinaryIO, filename: str) -> dict[str, Any]:
        """
        Парсит файл и возвращает результат в виде словаря.

        :param file_stream: Поток байтов файла.
        :param filename: Имя файла (может потребоваться для определения типа).
        :return: Словарь с результатами парсинга.
        """
        pass

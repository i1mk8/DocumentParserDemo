import shutil
from os import path
from typing import BinaryIO, Any
from tempfile import TemporaryDirectory

from doc_layout_parser import DocumentParser as DocumentParserLib

from document_parser_app.domain.base_document_parser import BaseDocumentParser


class DocumentParser(BaseDocumentParser):
    """
    Реализация парсера, использующая библиотеку DocumentParser.
    """
    
    _parser: DocumentParserLib = DocumentParserLib()

    def parse(self, file_stream: BinaryIO, filename: str) -> dict[str, Any]:
        """
        Парсит документ, сохраняя его во временную директорию, так как 
        библиотека DocumentParser работает с путями к файлам.
        """
        with TemporaryDirectory() as temp_dir:
            temp_path = path.join(temp_dir, filename)
            
            with open(temp_path, 'wb') as temp_file:
                shutil.copyfileobj(file_stream, temp_file)
            
            return self._parser.parse(temp_path).to_dict()

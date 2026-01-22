from dishka import Provider, Scope, provide

from document_parser_app.domain.base_document_parser import BaseDocumentParser
from document_parser_app.infrastructure.document_parser import DocumentParser
from document_parser_app.application.document_service import DocumentService


class AppProvider(Provider):
    @provide(scope=Scope.APP)
    def get_document_parser(self) -> BaseDocumentParser:
        return DocumentParser()

    @provide(scope=Scope.APP)
    def get_document_service(self, parser: BaseDocumentParser) -> DocumentService:
        return DocumentService(parser)

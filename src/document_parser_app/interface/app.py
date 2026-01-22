from flask import Flask
from asgiref.wsgi import WsgiToAsgi
from dishka import make_container
from dishka.integrations.flask import FlaskProvider, setup_dishka

from document_parser_app.interface.router import web
from document_parser_app.infrastructure.database import Database
from document_parser_app.interface.container import AppProvider


def create_app():
    """
    Фабрика приложения Flask.
    """
    app = Flask(__name__)
    
    # Регистрируем Blueprint
    app.register_blueprint(web)
    
    # Инициализация БД перед каждым запросом (идемпотентная, проверяет флаг)
    # Используем 'ленивую' инициализацию базы данных перед первым запросом.
    # Это необходимо, так как Beanie (асинхронный ODM) требует активного Event Loop для инициализации.
    # В Flask + Gunicorn цикл событий создается только в момент обработки запроса, поэтому
    # мы не можем инициализировать БД на уровне модуля или фабрики create_app.
    # Метод Database.init() идемпотентен: он выполнится только один раз.
    @app.before_request
    async def initialize_db():
        await Database.init()

    # Настраиваем Dishka
    container = make_container(AppProvider(), FlaskProvider())
    setup_dishka(container=container, app=app, auto_inject=True)

    return WsgiToAsgi(app)

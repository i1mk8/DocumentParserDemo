from io import BytesIO
import json
from http import HTTPStatus

from flask import Blueprint, render_template, request, jsonify, send_file, current_app
from dishka.integrations.flask import FromDishka, inject

from document_parser_app.application.document_service import DocumentService

web = Blueprint('web', __name__)


@web.route('/')
async def index():
    """
    Главная страница.
    """
    return render_template('index.html')


@web.route('/upload', methods=['POST'])
@inject
async def upload(service: FromDishka[DocumentService]):
    """
    Обработка загрузки файла.
    Принимает файл, парсит его и сохраняет результат в БД.
    """
    if 'file' not in request.files:
        return jsonify({'error': 'Файл не найден'}), HTTPStatus.BAD_REQUEST
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'Файл не выбран'}), HTTPStatus.BAD_REQUEST

    if file:
        try:
            document = await service.process_document(file.stream, file.filename)
            
            # Возвращаем JSON представления документа, который Beanie умеет сериализовать
            # Используем .model_dump() для Pydantic v2 (Beanie использует Pydantic)
            return jsonify(document.model_dump(by_alias=True, mode='json'))
            
        except Exception as e:
            current_app.logger.error(f'Ошибка при обработке файла: {e}')
            return jsonify({'error': str(e)}), HTTPStatus.INTERNAL_SERVER_ERROR
            
    return jsonify({'error': 'Неизвестная ошибка'}), HTTPStatus.INTERNAL_SERVER_ERROR


@web.route('/documents', methods=['GET'])
@inject
async def get_documents(service: FromDishka[DocumentService]):
    """
    Получение списка последних документов.
    """
    try:
        limit = request.args.get('limit', default=10, type=int)
        documents = await service.get_recent_documents(limit=limit)
        return jsonify([doc.model_dump(by_alias=True, mode='json') for doc in documents])
    except Exception as e:
        current_app.logger.error(f'Ошибка при получении списка документов: {e}')
        return jsonify({'error': str(e)}), HTTPStatus.INTERNAL_SERVER_ERROR


@web.route('/documents/<document_id>', methods=['GET'])
@inject
async def get_document(document_id, service: FromDishka[DocumentService]):
    """
    Получение одного документа по ID.
    """
    try:
        document = await service.get_document(document_id)
        if not document:
            return jsonify({'error': 'Документ не найден'}), HTTPStatus.NOT_FOUND
        return jsonify(document.model_dump(by_alias=True, mode='json'))
    except Exception as e:
        return jsonify({'error': str(e)}), HTTPStatus.INTERNAL_SERVER_ERROR


@web.route('/documents/<document_id>', methods=['DELETE'])
@inject
async def delete_document(document_id, service: FromDishka[DocumentService]):
    """
    Удаление документа.
    """
    try:
        success = await service.delete_document(document_id)
        if not success:
            return jsonify({'error': 'Документ не найден'}), HTTPStatus.NOT_FOUND
        return jsonify({'status': 'ok'})
    except Exception as e:
        return jsonify({'error': str(e)}), HTTPStatus.INTERNAL_SERVER_ERROR


@web.route('/download/<document_id>', methods=['GET'])
@inject
async def download_json(document_id, service: FromDishka[DocumentService]):
    """
    Скачивание результата парсинга в виде JSON-файла.
    """
    try:
        document = await service.get_document(document_id)
        if not document:
            return 'Документ не найден', HTTPStatus.NOT_FOUND
        
        # Конвертируем JSON контент документа в строку
        # ensure_ascii=False позволяет сохранить кириллицу
        json_str = json.dumps(document.content, ensure_ascii=False, indent=4)
        
        # Создаем поток в памяти
        mem_stream = BytesIO(json_str.encode('utf-8'))
        mem_stream.seek(0)
        
        return send_file(
            mem_stream,
            mimetype='application/json',
            as_attachment=True,
            download_name=f'{document.filename}.json'
        )
    except Exception as e:
         return jsonify({'error': str(e)}), HTTPStatus.INTERNAL_SERVER_ERROR

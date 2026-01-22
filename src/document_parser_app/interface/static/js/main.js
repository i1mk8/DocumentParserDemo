document.addEventListener('DOMContentLoaded', () => {
    const fileInput = document.getElementById('file-input');
    const dropZone = document.getElementById('drop-zone');
    const uploadStatus = document.getElementById('upload-status');
    const documentsList = document.getElementById('documents-list');

    const modal = document.getElementById('preview-modal');
    const modalClose = document.getElementById('modal-close');
    const modalFilename = document.getElementById('modal-filename');
    const modalDownload = document.getElementById('modal-download');
    const jsonPreview = document.getElementById('json-preview');

    // Загрузка последних документов при старте
    loadRecentDocuments();

    // Изменение в выборе файла
    fileInput.addEventListener('change', handleFileSelect);

    // Drag & Drop
    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('dragover');
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('dragover');
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('dragover');
        if (e.dataTransfer.files.length) {
            handleFile(e.dataTransfer.files[0]);
        }
    });

    // Закрытие модального окна
    modalClose.addEventListener('click', closeModal);
    modal.addEventListener('click', (e) => {
        if (e.target === modal) closeModal();
    });

    function handleFileSelect(e) {
        if (e.target.files.length) {
            handleFile(e.target.files[0]);
        }
    }

    async function handleFile(file) {
        uploadStatus.textContent = `Загрузка ${file.name}...`;

        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await fetch('/upload', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) throw new Error('Ошибка загрузки');

            const data = await response.json();
            uploadStatus.textContent = '';

            // Показ результата
            openModal(data);

            // Обновление списка
            loadRecentDocuments();

        } catch (error) {
            console.error(error);
            uploadStatus.textContent = `Ошибка: ${error.message}`;
        }
    }

    async function loadRecentDocuments() {
        try {
            const response = await fetch('/documents?limit=12');
            const docs = await response.json();
            renderDocuments(docs);
        } catch (error) {
            console.error('Failed to load documents', error);
        }
    }

    function renderDocuments(docs) {
        documentsList.innerHTML = '';
        docs.forEach(doc => {
            const card = document.createElement('div');
            card.className = 'doc-card';
            card.onclick = (e) => {
                // Предотвращение открытия модального окна при клике на действия
                if (e.target.closest('.doc-actions')) return;
                openModal(doc);
            };

            const date = new Date(doc.created_at).toLocaleString('ru-RU');

            card.innerHTML = `
                <div class="doc-info">
                    <div class="doc-name" title="${doc.filename}">${doc.filename}</div>
                    <div class="doc-date">${date}</div>
                </div>
                <div class="doc-actions">
                    <a href="/download/${doc._id}" class="btn-icon" title="Скачать" download onclick="event.stopPropagation()">
                        <svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4m4-5 5 5 5-5m-5 5V3"></path></svg>
                    </a>
                    <button class="btn-icon delete-btn" title="Удалить" data-id="${doc._id}">
                        <svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path d="M3 6h18m-2 0v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path></svg>
                    </button>
                </div>
            `;

            // Обработчик удаления
            card.querySelector('.delete-btn').addEventListener('click', async (e) => {
                e.stopPropagation();
                await deleteDocument(doc._id);
                loadRecentDocuments();
            });

            documentsList.appendChild(card);
        });
    }

    async function deleteDocument(id) {
        await fetch(`/documents/${id}`, { method: 'DELETE' });
    }

    function openModal(doc) {
        modalFilename.textContent = doc.filename;
        modalDownload.href = `/download/${doc._id}`;

        // Красивое форматирование JSON
        jsonPreview.textContent = JSON.stringify(doc.content, null, 2);

        modal.classList.remove('hidden');
        // Инициация перерисовки для корректной анимации
        void modal.offsetWidth;
        modal.classList.add('visible');
    }

    function closeModal() {
        modal.classList.remove('visible');
        setTimeout(() => {
            modal.classList.add('hidden');
        }, 300); // Соответствует времени перехода в CSS

        // Очистка input для возможности повторной загрузки того же файла
        fileInput.value = '';
    }
});

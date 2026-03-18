# FastAPI File Manager

[![Python Version](https://img.shields.io/badge/python-3.11+-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100.0-green)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Сервис для **загрузки, скачивания и удаления файлов** с поддержкой потоковой передачи, диапазонов и аутентификации пользователей.

---

## 📌 Особенности

- Загрузка файлов с поддержкой частичной передачи (resume).
- Скачивание файлов с поддержкой HTTP Range.
- Безопасное удаление файлов с проверкой прав пользователя.
- Асинхронная обработка запросов с FastAPI.
- Встроенный логгер для отслеживания ошибок и неожиданных событий.
- Поддержка больших файлов с разделением на чанки.
- Простая интеграция с пользовательской системой аутентификации.

---

## ⚙ Установка

Установка:
1. Клонируйте репозиторий:
```bash
   git clone https://github.com/gret13/FastApiFilesStorageHTTP.git
   cd FastApiFilesStorageHTTP
```

2. Создайте виртуальное окружение и активируйте его:
```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   venv\Scripts\activate     # Windows
```

3. Установите зависимости:
```bash
   pip install -r requirements.txt
```

Запуск сервера:
```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

API будет доступно по адресу: http://localhost:8000

Или запустить 
```bash
   python main.py
```

API будет доступно по адресу: http://IP-adress-server:18810 настроено в config.py

Endpoints:

1. Загрузка файла
   
   POST /upload
   
   Заголовки:
     - X-File-Path: имя файла
     - X-File-Size: размер файла в байтах
     - Аутентификация через Depends(authenticate)
   
   Пример curl:
   ```bash
     curl -X POST "http://localhost:8000/upload" \
          -H "X-File-Path: example.txt" \
          -H "X-File-Size: 12345" \
          --data-binary "@example.txt"
   ```
   
   Успешный ответ (файл загружен полностью):
   ```json
   {
      "detail": "<file_hash>"
   }
   ```
   
   ## Ошибка
   Недостаточно данных
   ```json
   {
      "detail": "File not full. 5000/12345"
   }
   ```

3. Скачивание файла
   
   GET /download/{file_hash}
   
   Поддерживает Range-запросы для частичного скачивания.
   
   Пример curl:
   ```bash
     curl -H "Range: bytes=0-1023" "/download/<file_hash>" -o part1.bin
     curl "/download/<file_hash>" -o full_file.bin
   ```

   Заголовки ответа при частичном скачивании:
     - Accept-Ranges: bytes
     - Content-Length: 1024
     - Content-Range: bytes 0-1023/<file_size>
     - Content-Type: application/octet-stream
   
   Полный файл (без Range):
     - Accept-Ranges: bytes
     - Content-Length: <file_size>
     - Content-Type: application/octet-stream

   ## Ошибки:
   Файл не найден (404)   
   ```json
   {
      "detail": "File not found"
   }
   ```
   Неверный Range (416)
   ```json
   {
      "detail": "Range not satisfiable"
   }
   ```
   Некорректный Range Header (400)
   ```json
   {
      "detail": "Invalid Range Header"
   }
   ```

5. Удаление файла
   
   DELETE /delete/{file_hash}
   
   Проверяет права пользователя перед удалением.

   Пример curl:
   ```bash
     curl -X DELETE "/delete/<file_hash>" \
          -H "Authorization: Bearer <token>"
   ```

   ## Успешный ответ
   ```json
     {
       "status_code": 200,
       "detail": "OK"
     }
   ```
   
   ## Ошибки:
   Файл не существует (400)
   ```json
   {
      "detail": "Wrong file hash"
   }
   ```
   Нет прав доступа (403)
   ```json
   {
      "detail": "Not authorized"
   }
   ```

Лицензия:
MIT License © 2026

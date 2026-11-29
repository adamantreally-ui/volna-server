FROM python:3.10-slim

# Устанавливаем ffmpeg и nodejs (для обхода JS-защиты YouTube)
RUN apt-get update && \
    apt-get install -y ffmpeg nodejs && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD gunicorn --bind 0.0.0.0:$PORT --workers 1 --threads 4 app:app

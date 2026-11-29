FROM python:3.10-slim

# Устанавливаем ffmpeg, nodejs, git и компиляторы
RUN apt-get update && \
    apt-get install -y ffmpeg nodejs git npm build-essential && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Клонируем и собираем PO Token Provider
RUN git clone --single-branch --branch 2.0.2 https://github.com/Brainicism/bgutil-ytdlp-pot-provider.git /app/pot-provider && \
    cd /app/pot-provider/server && \
    npm ci && \
    npx tsc

# Устанавливаем зависимости Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем остальной код
COPY . .

# Запускаем PO Token Provider в фоне, а затем наш Flask-сервер
CMD node /app/pot-provider/server/build/main.js & \
    gunicorn --bind 0.0.0.0:$PORT --workers 1 --threads 4 app:app

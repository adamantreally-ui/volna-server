FROM python:3.10-slim

RUN apt-get update && \
    apt-get install -y ffmpeg nodejs git npm build-essential && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

RUN git clone --single-branch --branch 2.0.2 https://github.com/Brainicism/bgutil-ytdlp-pot-provider.git /app/pot-provider && \
    cd /app/pot-provider/server && \
    npm ci && \
    npx tsc

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD node /app/pot-provider/server/build/main.js & \
    gunicorn --bind 0.0.0.0:$PORT --workers 1 --threads 4 app:app

from flask import Flask, request, jsonify
import yt_dlp
import os

app = Flask(__name__)

@app.route('/healthz')
def health_check():
    return jsonify({"status": "ok"}), 200

@app.route('/get_audio')
def get_audio():
    query = request.args.get('q')
    if not query:
        return jsonify({"error": "No query provided"}), 400

    # Читаем куки из переменной окружения
    cookies_content = os.environ.get('YT_COOKIES')
    cookies_path = None

    if cookies_content:
        cookies_path = 'youtube_cookies.txt'
        with open(cookies_path, 'w') as f:
            f.write(cookies_content)

    ydl_opts = {
        'format': 'bestaudio/best',
        'noplaylist': True,
        'quiet': True,
        'no_warnings': True,
        'extract_flat': False,
    }

    if cookies_path:
        ydl_opts['cookiefile'] = cookies_path

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(f"ytsearch1:{query}", download=False)
            
            if 'entries' in info and len(info['entries']) > 0:
                video = info['entries'][0]
                
                # 1. Пробуем взять прямую ссылку, если yt-dlp уже нашел её
                if video.get('url'):
                    return jsonify({"url": video['url']})
                
                # 2. Если ссылки нет, перебираем форматы
                audio_formats = []
                for f in video.get('formats', []):
                    if f.get('acodec') != 'none': # Ищем всё, где есть звук
                        audio_formats.append(f)
                
                if audio_formats:
                    # Ищем чистый звук (без видео)
                    for af in audio_formats:
                        if af.get('vcodec') == 'none':
                            return jsonify({"url": af.get('url')})
                    
                    # Если чистого звука нет, возвращаем любой формат со звуком
                    return jsonify({"url": audio_formats[-1].get('url')})

            return jsonify({"error": "Not found"}), 404
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8000))
    app.run(host='0.0.0.0', port=port)

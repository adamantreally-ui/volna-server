from flask import Flask, request, jsonify
import yt_dlp
import os

app = Flask(__name__)

# Получаем API-ключ из переменных окружения (чтобы клиент мог авторизоваться)
API_KEY = os.environ.get('YTDLP_API_KEY')

def check_auth(req):
    if API_KEY and req.headers.get('X-Api-Key') != API_KEY:
        return False
    return True

@app.route('/healthz')
def health_check():
    return jsonify({"status": "ok"}), 200

# Эндпоинт для получения аудио
@app.route('/audio')
def get_audio():
    if not check_auth(request):
        return jsonify({"error": "Unauthorized"}), 401
        
    query = request.args.get('q') or request.args.get('query')
    if not query:
        return jsonify({"error": "No query provided"}), 400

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
        # СЮДА МЫ ВСТАВИМ ПРОКСИ ПОЗЖЕ, КОГДА КУПИШЬ
        # 'proxy': 'http://user:pass@ip:port',
        'extractor_args': {
            'youtubepot-bgutilhttp': {'base_url': 'http://127.0.0.1:4416'},
            'youtube': {
                'player_client': ['mweb', 'tv', 'web_safari'],
                'player_skip': ['webpage', 'configs'],
            }
        }
    }

    if cookies_path:
        ydl_opts['cookiefile'] = cookies_path

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(f"ytsearch1:{query}", download=False)
            
            if 'entries' in info and len(info['entries']) > 0:
                video = info['entries'][0]
                if video.get('url'):
                    return jsonify({"url": video['url']})
                
                for fmt in video.get('formats', []):
                    if fmt.get('acodec') != 'none':
                        return jsonify({"url": fmt.get('url')})

            return jsonify({"error": "Not found"}), 404
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Заглушки для /search и /artist, если они нужны клиенту
@app.route('/search')
def search():
    if not check_auth(request): return jsonify({"error": "Unauthorized"}), 401
    return jsonify({"results": []}) # Клиент сам разберется

@app.route('/artist')
def artist():
    if not check_auth(request): return jsonify({"error": "Unauthorized"}), 401
    return jsonify({"results": []})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8000))
    app.run(host='0.0.0.0', port=port)

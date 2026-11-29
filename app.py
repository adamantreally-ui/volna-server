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
        'http_headers': {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15',
        },
        'extractor_args': {
            # Явно указываем адрес нашего PO Token Provider
            'youtubepot-bgutilhttp': {
                'base_url': 'http://127.0.0.1:4416',
            },
            # Указываем комбинацию клиентов, которая чаще всего обходит защиту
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
                
                # Пробуем взять ссылку напрямую
                if video.get('url'):
                    return jsonify({"url": video['url']})
                
                # Если нет, перебираем форматы
                for fmt in video.get('formats', []):
                    if fmt.get('acodec') != 'none':
                        return jsonify({"url": fmt.get('url')})

            return jsonify({"error": "Not found"}), 404
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8000))
    app.run(host='0.0.0.0', port=port)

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
        # 1. Используем curl_cffi для имитации браузера
        'impersonate': 'chrome',
        'http_headers': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        },
        'extractor_args': {
            # 2. Указываем, где искать PO Token Provider
            'youtubepot-bgutilhttp': {
                'base_url': 'http://127.0.0.1:4416',
            },
            # 3. Принудительно используем клиенты, которые поддерживают PO Token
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

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8000))
    app.run(host='0.0.0.0', port=port)

from flask import Flask, request, jsonify
import yt_dlp

app = Flask(__name__)

@app.route('/get_audio')
def get_audio():
    query = request.args.get('q')
    if not query:
        return jsonify({"error": "No query provided"}), 400

    ydl_opts = {
        'format': 'bestaudio/best',
        'noplaylist': True,
        'quiet': True,
        'no_warnings': True,
        'extract_flat': False
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # Ищем первый результат по запросу
            info = ydl.extract_info(f"ytsearch1:{query}", download=False)
            if 'entries' in info and len(info['entries']) > 0:
                video = info['entries'][0]
                # Находим лучший аудио формат
                for format in video.get('formats', []):
                    if format.get('acodec') != 'none' and format.get('vcodec') == 'none':
                        return jsonify({"url": format.get('url')})
                return jsonify({"url": video.get('url')})
            return jsonify({"error": "Not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
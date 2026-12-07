"""
TLS, JA3, Web Scraping Educational Tool
A Flask web application demonstrating advanced web security and scraping concepts
"""

from flask import Flask, render_template, request, jsonify
import sys
from pathlib import Path

# Add modules directory to path
sys.path.insert(0, str(Path(__file__).parent / 'modules'))

from modules.tls_inspector import TLSInspector
from modules.ja3_fingerprint import JA3Fingerprint
from modules.scraper import WebScraper

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-key-change-in-production'

# Initialize modules
tls_inspector = TLSInspector()
ja3_fingerprint = JA3Fingerprint()
web_scraper = WebScraper()


@app.route('/')
def index():
    """Home page with overview of all concepts"""
    return render_template('index.html')


@app.route('/tls')
def tls_page():
    """TLS Inspector - View TLS/SSL certificate details"""
    return render_template('tls.html')


@app.route('/api/tls/inspect', methods=['POST'])
def tls_inspect():
    """API endpoint to inspect TLS certificate of a domain"""
    data = request.get_json()
    hostname = data.get('hostname', '').strip()
    
    if not hostname:
        return jsonify({'error': 'Hostname is required'}), 400
    
    try:
        result = tls_inspector.inspect_tls(hostname)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/ja3')
def ja3_page():
    """JA3 Fingerprinting - Generate and analyze JA3 fingerprints"""
    return render_template('ja3.html')


@app.route('/api/ja3/generate', methods=['POST'])
def ja3_generate():
    """API endpoint to generate JA3 fingerprint"""
    data = request.get_json()
    hostname = data.get('hostname', '').strip()
    
    if not hostname:
        return jsonify({'error': 'Hostname is required'}), 400
    
    try:
        result = ja3_fingerprint.generate_ja3(hostname)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/scraper')
def scraper_page():
    """Web Scraper - Scrape websites with robots.txt respect"""
    return render_template('scraper.html')


@app.route('/api/scraper/check-robots', methods=['POST'])
def check_robots():
    """API endpoint to check robots.txt"""
    data = request.get_json()
    url = data.get('url', '').strip()
    
    if not url:
        return jsonify({'error': 'URL is required'}), 400
    
    try:
        result = web_scraper.check_robots(url)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/scraper/scrape', methods=['POST'])
def scrape_page():
    """API endpoint to scrape a webpage"""
    data = request.get_json()
    url = data.get('url', '').strip()
    respect_robots = data.get('respect_robots', True)
    
    if not url:
        return jsonify({'error': 'URL is required'}), 400
    
    try:
        result = web_scraper.scrape(url, respect_robots)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/about')
def about_page():
    """About page explaining all concepts"""
    return render_template('about.html')


@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors"""
    return render_template('404.html'), 404


@app.errorhandler(500)
def server_error(e):
    """Handle 500 errors"""
    return render_template('500.html'), 500


if __name__ == '__main__':
    # Create necessary directories
    Path('modules').mkdir(exist_ok=True)
    Path('templates').mkdir(exist_ok=True)
    Path('static/css').mkdir(parents=True, exist_ok=True)
    Path('static/js').mkdir(parents=True, exist_ok=True)
    
    print("=" * 60)
    print("TLS, JA3 & Web Scraping Educational Tool")
    print("=" * 60)
    print("\n🔒 TLS Inspector: Analyze SSL/TLS certificates")
    print("🔑 JA3 Fingerprint: Generate client fingerprints")
    print("🤖 Web Scraper: Scrape with robots.txt respect")
    print("\nAccess the application at: http://127.0.0.1:5000")
    print("=" * 60 + "\n")
    
    app.run(debug=True, host='127.0.0.1', port=5000)

# t's an educational security dashboard — type any website name and see, live, how its TLS certificate works, what fingerprint your Python client has, and what data its pages contain — with the actual Python code shown next to each result."
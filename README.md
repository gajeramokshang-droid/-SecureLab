# 🔐 SecureLab — TLS, JA3 & Web Scraping Educational Tool

A full-stack educational web application demonstrating **TLS inspection**, **JA3 fingerprinting**,
**BeautifulSoup4 HTML parsing**, **socket DNS resolution**, and **robots.txt compliance** — with a
dark-themed UI built on Flask.

---

## 🚀 Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app
python app.py
```

Then open: **http://127.0.0.1:5000**

---

## 🛠️ Features & Pages

| Page | URL | Covers |
|------|-----|--------|
| **Home** | `/` | Overview, flow diagrams, concept reference |
| **TLS Inspector** | `/tls` | ssl, socket, X.509 cert parsing |
| **JA3 Fingerprint** | `/ja3` | JA3 algorithm, hashlib.md5, cipher enumeration |
| **Web Scraper** | `/scraper` | robots.txt, BeautifulSoup4, socket DNS |
| **About** | `/about` | Full concept documentation for all 5 technologies |

---

## 📚 Concepts Covered

### 🔒 TLS / SSL
- TLS handshake steps (Client Hello → Finished)
- X.509 certificate parsing: subject, issuer, SANs, validity
- Cipher suite analysis (name, protocol, bits)
- TLS version detection (1.0 through 1.3)
- Python `ssl.create_default_context()` and `ssl.SSLContext`

### 🔑 JA3 Fingerprinting
- What JA3 is and why it was invented
- The 5 Client Hello fields: TLS Version, Ciphers, Extensions, Elliptic Curves, EC Point Formats
- How the MD5 hash is computed from a comma-joined string
- Use cases: bot detection, malware identification, threat intelligence
- Known fingerprint database comparison

### 🌐 socket
- `socket.gethostbyname()` — DNS to IPv4
- `socket.getaddrinfo()` — full address info with IPv4+IPv6
- `socket.create_connection()` — TCP socket creation
- How socket underlies every HTTPS connection

### 🍜 BeautifulSoup4
- Parsing HTML into a navigable tree
- `find()`, `find_all()`, `select()` (CSS selectors)
- Extracting text, links, images, forms, headings
- Different parsers: `html.parser`, `lxml`, `html5lib`

### 🤖 robots.txt (urllib.robotparser)
- Robots Exclusion Protocol format
- `RobotFileParser.read()` and `can_fetch()`
- `Crawl-delay` and `Sitemap` directives
- Ethical scraping guidelines

---

## 📁 Project Structure

```
.
├── app.py                      # Flask app + API routes
├── requirements.txt
├── README.md
├── modules/
│   ├── __init__.py
│   ├── tls_inspector.py        # ssl + socket TLS inspection
│   ├── ja3_fingerprint.py      # JA3 fingerprint generation
│   └── scraper.py              # BeautifulSoup + robotparser scraper
├── templates/
│   ├── base.html               # Shared layout (navbar, footer)
│   ├── index.html              # Home page
│   ├── tls.html                # TLS Inspector tool
│   ├── ja3.html                # JA3 Fingerprint tool
│   ├── scraper.html            # Web Scraper tool
│   └── about.html              # Concept documentation
└── static/
    ├── css/style.css           # Dark-theme UI styles
    └── js/app.js               # Navbar, scroll animations
```

---

## 🔌 API Endpoints

| Method | URL | Body | Description |
|--------|-----|------|-------------|
| POST | `/api/tls/inspect` | `{"hostname": "google.com"}` | Inspect TLS certificate |
| POST | `/api/ja3/generate` | `{"hostname": "github.com"}` | Generate JA3 fingerprint |
| POST | `/api/scraper/check-robots` | `{"url": "https://..."}` | Parse robots.txt |
| POST | `/api/scraper/scrape` | `{"url": "...", "respect_robots": true}` | Scrape a page |

---

## ⚙️ Tech Stack

| Technology | Purpose |
|------------|---------|
| **Python 3.10+** | Core language |
| **Flask** | Web framework |
| **ssl** (stdlib) | TLS connections and certificate inspection |
| **socket** (stdlib) | DNS resolution and TCP connections |
| **hashlib** (stdlib) | MD5 hashing for JA3 |
| **urllib.robotparser** (stdlib) | robots.txt parsing |
| **BeautifulSoup4** | HTML parsing and data extraction |
| **urllib.request** | HTTPS page fetching |

---

## ⚠️ Disclaimer

This tool is built for **educational purposes only**. Only connect to and scrape websites you have
permission to access. Always respect `robots.txt` and a site's Terms of Service.

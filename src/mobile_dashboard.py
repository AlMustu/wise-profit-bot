"""
Mobile Dashboard PWA
Progressive Web App for mobile monitoring.
"""
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading


# HTML Template for PWA
PWA_HTML = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=no">
    <meta name="theme-color" content="#1a1a2e">
    <meta name="apple-mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
    <link rel="manifest" href="/manifest.json">
    <title>Crypto Bot Dashboard</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            color: #eee;
            min-height: 100vh;
            padding: 16px;
        }
        
        .header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 20px;
        }
        
        .header h1 {
            font-size: 24px;
            background: linear-gradient(90deg, #00d4ff, #7928ca);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        
        .status {
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 14px;
        }
        
        .status-dot {
            width: 10px;
            height: 10px;
            border-radius: 50%;
            background: #00ff88;
            animation: pulse 2s infinite;
        }
        
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
        
        .card {
            background: rgba(255,255,255,0.05);
            border-radius: 16px;
            padding: 20px;
            margin-bottom: 16px;
            border: 1px solid rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
        }
        
        .card-title {
            font-size: 14px;
            color: #888;
            margin-bottom: 8px;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        
        .big-number {
            font-size: 36px;
            font-weight: 700;
        }
        
        .positive { color: #00ff88; }
        .negative { color: #ff4757; }
        
        .stats-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 12px;
        }
        
        .stat-box {
            background: rgba(255,255,255,0.03);
            padding: 16px;
            border-radius: 12px;
            text-align: center;
        }
        
        .stat-label {
            font-size: 12px;
            color: #888;
            margin-bottom: 4px;
        }
        
        .stat-value {
            font-size: 20px;
            font-weight: 600;
        }
        
        .positions-list {
            margin-top: 12px;
        }
        
        .position-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 12px;
            background: rgba(255,255,255,0.03);
            border-radius: 8px;
            margin-bottom: 8px;
        }
        
        .position-symbol {
            font-weight: 600;
            font-size: 16px;
        }
        
        .position-pnl {
            font-weight: 600;
        }
        
        .btn {
            width: 100%;
            padding: 16px;
            border: none;
            border-radius: 12px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            margin-top: 12px;
            transition: transform 0.2s;
        }
        
        .btn:active {
            transform: scale(0.98);
        }
        
        .btn-pause {
            background: linear-gradient(90deg, #ff4757, #ff6b7a);
            color: white;
        }
        
        .btn-resume {
            background: linear-gradient(90deg, #00ff88, #00d4ff);
            color: black;
        }
        
        .refresh-time {
            text-align: center;
            font-size: 12px;
            color: #666;
            margin-top: 20px;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>🤖 CryptoBot</h1>
        <div class="status">
            <div class="status-dot" id="status-dot"></div>
            <span id="status-text">Running</span>
        </div>
    </div>
    
    <div class="card">
        <div class="card-title">Total P&L</div>
        <div class="big-number" id="total-pnl">$0.00</div>
    </div>
    
    <div class="card">
        <div class="card-title">Today</div>
        <div class="stats-grid">
            <div class="stat-box">
                <div class="stat-label">P&L Today</div>
                <div class="stat-value" id="today-pnl">$0.00</div>
            </div>
            <div class="stat-box">
                <div class="stat-label">Win Rate</div>
                <div class="stat-value" id="win-rate">0%</div>
            </div>
            <div class="stat-box">
                <div class="stat-label">Trades</div>
                <div class="stat-value" id="trades-count">0</div>
            </div>
            <div class="stat-box">
                <div class="stat-label">Balance</div>
                <div class="stat-value" id="balance">$0</div>
            </div>
        </div>
    </div>
    
    <div class="card">
        <div class="card-title">Open Positions</div>
        <div class="positions-list" id="positions">
            <div style="color:#666;text-align:center;padding:20px;">No open positions</div>
        </div>
    </div>
    
    <div class="card">
        <div class="card-title">Manual Scan</div>
        <div style="display:flex; gap:10px;">
            <input type="text" id="scan-symbol" placeholder="BTC/USDT" style="flex:1; padding:12px; border-radius:8px; border:none; background:rgba(255,255,255,0.1); color:white;">
            <button onclick="scanSymbol()" style="padding:12px 20px; border-radius:8px; border:none; background:#00d4ff; color:black; font-weight:bold; cursor:pointer;">Scan</button>
        </div>
        <div id="scan-result" style="margin-top:10px; font-size:14px; color:#ccc; white-space: pre-wrap;"></div>
    </div>
    
    <button class="btn btn-pause" id="control-btn" onclick="toggleBot()">
        ⏸️ Pause Trading
    </button>
    
    <div class="refresh-time" id="refresh-time">Last updated: --</div>
    
    <script>
        let isPaused = false;
        
        async function fetchData() {
            try {
                const response = await fetch('/api/status');
                const data = await response.json();
                updateUI(data);
            } catch (e) {
                document.getElementById('status-text').textContent = 'Offline';
                document.getElementById('status-dot').style.background = '#ff4757';
            }
        }
        
        function updateUI(data) {
            // Update P&L
            const totalPnl = data.total_pnl || 0;
            const pnlEl = document.getElementById('total-pnl');
            pnlEl.textContent = '$' + totalPnl.toFixed(2);
            pnlEl.className = 'big-number ' + (totalPnl >= 0 ? 'positive' : 'negative');
            
            // Update stats
            document.getElementById('today-pnl').textContent = '$' + (data.today_pnl || 0).toFixed(2);
            document.getElementById('win-rate').textContent = (data.win_rate || 0).toFixed(1) + '%';
            document.getElementById('trades-count').textContent = data.trades || 0;
            document.getElementById('balance').textContent = '$' + (data.balance || 0).toFixed(0);
            
            // Update positions
            const positionsEl = document.getElementById('positions');
            if (data.positions && data.positions.length > 0) {
                positionsEl.innerHTML = data.positions.map(p => `
                    <div class="position-item">
                        <span class="position-symbol">${p.symbol}</span>
                        <span class="position-pnl ${p.pnl >= 0 ? 'positive' : 'negative'}">
                            ${p.pnl >= 0 ? '+' : ''}${p.pnl.toFixed(2)}%
                        </span>
                    </div>
                `).join('');
            } else {
                positionsEl.innerHTML = '<div style="color:#666;text-align:center;padding:20px;">No open positions</div>';
            }
            
            // Update status
            isPaused = data.is_paused || false;
            updateButton();
            
            // Update refresh time
            document.getElementById('refresh-time').textContent = 'Last updated: ' + new Date().toLocaleTimeString();
        }
        
        function updateButton() {
            const btn = document.getElementById('control-btn');
            if (isPaused) {
                btn.textContent = '▶️ Resume Trading';
                btn.className = 'btn btn-resume';
            } else {
                btn.textContent = '⏸️ Pause Trading';
                btn.className = 'btn btn-pause';
            }
        }
        
        async function toggleBot() {
            try {
                await fetch('/api/toggle', { method: 'POST' });
                isPaused = !isPaused;
                updateButton();
            } catch (e) {
                alert('Error: ' + e.message);
            }
        }
        
        // Initial fetch and auto-refresh
        fetchData();
        setInterval(fetchData, 5000);
        
        async function scanSymbol() {
            const input = document.getElementById('scan-symbol');
            const resultDiv = document.getElementById('scan-result');
            const symbol = input.value.toUpperCase();
            
            if (!symbol) return;
            
            resultDiv.innerHTML = '🔍 Scanning ' + symbol + '...';
            
            try {
                const response = await fetch('/api/scan', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({symbol: symbol})
                });
                const data = await response.json();
                
                if (data.error) {
                    resultDiv.innerHTML = '<span class="negative">Error: ' + data.error + '</span>';
                } else {
                    const color = data.signal === 'BUY' ? 'positive' : (data.signal === 'SELL' ? 'negative' : '');
                    resultDiv.innerHTML = `
                        <div>Signal: <span class="${color}" style="font-weight:bold">${data.signal}</span></div>
                        <div>Score: ${data.score.toFixed(1)}/100</div>
                        <div>Price: $${data.current_price}</div>
                        <div style="font-size:12px; margin-top:5px; color:#888">${data.reason}</div>
                    `;
                }
            } catch (e) {
                resultDiv.innerHTML = '<span class="negative">Network Error</span>';
            }
        }

    </script>
</body>
</html>'''

MANIFEST_JSON = '''{
    "name": "Crypto Trading Bot",
    "short_name": "CryptoBot",
    "description": "Monitor and control your crypto trading bot",
    "start_url": "/",
    "display": "standalone",
    "background_color": "#1a1a2e",
    "theme_color": "#1a1a2e",
    "icons": [
        {
            "src": "/icon-192.png",
            "sizes": "192x192",
            "type": "image/png"
        },
        {
            "src": "/icon-512.png",
            "sizes": "512x512",
            "type": "image/png"
        }
    ]
}'''

SW_JS = '''
const CACHE_NAME = 'cryptobot-v1';
const urlsToCache = ['/'];

self.addEventListener('install', event => {
    event.waitUntil(
        caches.open(CACHE_NAME).then(cache => cache.addAll(urlsToCache))
    );
});

self.addEventListener('fetch', event => {
    event.respondWith(
        caches.match(event.request).then(response => response || fetch(event.request))
    );
});
'''


class MobileDashboard:
    """
    Mobile-friendly PWA dashboard for the trading bot.
    """
    
    def __init__(self, bot_engine=None, port: int = 8080):
        self.bot_engine = bot_engine
        self.port = port
        self.server = None
        self.is_paused = False
    
    def get_status_data(self) -> dict:
        """
        Get current bot status for API.
        """
        if not self.bot_engine:
            return {
                'total_pnl': 0,
                'today_pnl': 0,
                'win_rate': 0,
                'trades': 0,
                'balance': 0,
                'positions': [],
                'is_paused': self.is_paused
            }
        
        try:
            # Get from bot engine
            trades = self.bot_engine.db.get_all_trades()
            closed = [t for t in trades if t['status'] == 'CLOSED']
            open_trades = [t for t in trades if t['status'] == 'OPEN']
            
            total_pnl = sum(t.get('pnl', 0) for t in closed)
            wins = sum(1 for t in closed if t.get('pnl', 0) > 0)
            win_rate = (wins / len(closed) * 100) if closed else 0
            
            # Get balance
            balance = 0
            try:
                bal = self.bot_engine.exchange.fetch_balance()
                balance = bal.get('USDT', {}).get('total', 0) or 0
            except:
                pass
            
            # Format positions
            positions = []
            for t in open_trades[:5]:
                positions.append({
                    'symbol': t['symbol'],
                    'pnl': 0  # Would need current price to calculate
                })
            
            return {
                'total_pnl': round(total_pnl, 2),
                'today_pnl': round(total_pnl, 2),  # Simplified
                'win_rate': round(win_rate, 1),
                'trades': len(closed),
                'balance': round(balance, 2),
                'positions': positions,
                'is_paused': self.is_paused
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def create_handler(self):
        """
        Create HTTP request handler.
        """
        dashboard = self
        
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, format, *args):
                pass  # Suppress logs
            
            def do_GET(self):
                if self.path == '/':
                    self.send_response(200)
                    self.send_header('Content-Type', 'text/html')
                    self.end_headers()
                    self.wfile.write(PWA_HTML.encode())
                
                elif self.path == '/manifest.json':
                    self.send_response(200)
                    self.send_header('Content-Type', 'application/json')
                    self.end_headers()
                    self.wfile.write(MANIFEST_JSON.encode())
                
                elif self.path == '/sw.js':
                    self.send_response(200)
                    self.send_header('Content-Type', 'application/javascript')
                    self.end_headers()
                    self.wfile.write(SW_JS.encode())
                
                elif self.path == '/api/status':
                    self.send_response(200)
                    self.send_header('Content-Type', 'application/json')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    data = dashboard.get_status_data()
                    self.wfile.write(json.dumps(data).encode())
                
                else:
                    self.send_response(404)
                    self.end_headers()
            
            def do_POST(self):
                if self.path == '/api/toggle':
                    dashboard.is_paused = not dashboard.is_paused
                    self.send_response(200)
                    self.send_header('Content-Type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps({'paused': dashboard.is_paused}).encode())
                
                elif self.path == '/api/scan':
                    content_length = int(self.headers['Content-Length'])
                    post_data = self.rfile.read(content_length)
                    data = json.loads(post_data.decode('utf-8'))
                    symbol = data.get('symbol')
                    
                    if not symbol or not dashboard.bot_engine:
                        result = {'error': 'Invalid symbol or bot offline'}
                    else:
                        try:
                            # Run analysis
                            analysis = dashboard.bot_engine.analyze_pair(symbol)
                            # Sanitize (remove DataFrame/Objects)
                            result = {
                                'symbol': analysis['symbol'],
                                'signal': analysis['signal'],
                                'score': analysis.get('score', 0),
                                'current_price': analysis.get('current_price', 0),
                                'reason': analysis.get('reason', 'Unknown')
                            }
                        except Exception as e:
                            result = {'error': str(e)}
                            
                    self.send_response(200)
                    self.send_header('Content-Type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps(result).encode())
                    
                else:
                    self.send_response(404)
                    self.end_headers()
        
        return Handler
    
    def start(self):
        """
        Start the dashboard server.
        """
        Handler = self.create_handler()
        self.server = HTTPServer(('0.0.0.0', self.port), Handler)
        
        thread = threading.Thread(target=self.server.serve_forever)
        thread.daemon = True
        thread.start()
        
        print(f"[DASHBOARD] PWA running at http://localhost:{self.port}")
        print(f"[DASHBOARD] Access from your phone on the same network")
    
    def stop(self):
        """
        Stop the dashboard server.
        """
        if self.server:
            self.server.shutdown()


def get_local_ip() -> str:
    """
    Get local IP address for network access.
    """
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "localhost"

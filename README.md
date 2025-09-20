# 🔐 Anonymous Proxy Server Implementation

A powerful, multi-layered proxy server implementation with advanced anonymization features, IP spoofing, and traffic monitoring capabilities.

## 🌟 Features

### Core Proxy Functionality
- **HTTP/HTTPS Proxy Server** - Full support for both HTTP and HTTPS traffic
- **Thread-based Architecture** - Handles multiple concurrent connections
- **Connection Limits** - Configurable maximum connections for stability
- **Domain Blocking** - Block specific websites with customizable rules
- **Time-based Blocking** - Block sites during specific hours
- **Traffic Monitoring** - Real-time logging of visited domains and bandwidth usage

### Advanced Anonymization
- **Multi-country IP Spoofing** - Random IP addresses from 10+ countries
- **Location Randomization** - Fake geolocation data injection
- **User-Agent Rotation** - Random browser signatures
- **Header Manipulation** - Removes/replaces identifying HTTP headers
- **WebRTC Blocking** - Prevents WebRTC IP leaks
- **DNS Leak Protection** - Enhanced privacy features

### Supported Countries/Regions
🇺🇸 USA | 🇯🇵 Japan | 🇩🇪 Germany | 🇬🇧 UK | 🇸🇬 Singapore | 🇦🇺 Australia | 🇨🇦 Canada | 🇳🇱 Netherlands | 🇫🇷 France | 🇸🇪 Sweden

## 📁 Project Structure

```
proxy-server-implementation/
├── proxy_server.py              # Enhanced proxy with IP spoofing
├── anonymous_proxy.py           # Advanced anonymous proxy
├── ultra_anonymous_proxy.py     # Ultra anonymous with WebRTC blocking
├── proxy_server_old.py         # Original proxy implementation
├── dashboard.py                 # Web dashboard (future feature)
├── templates/
│   └── dashboard.html          # Dashboard UI template
└── README.md                   # This file
```

## 🚀 Quick Start

### Prerequisites
- Python 3.7+
- Basic networking knowledge
- Administrative privileges (for some features)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/hs-2428/proxys.git
   cd proxys
   ```

2. **Create virtual environment**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies** (if any)
   ```bash
   # No external dependencies required - uses Python standard library
   ```

### Basic Usage

#### 1. Standard Proxy Server
```bash
python3 proxy_server.py
```
- **Port**: 8080
- **Features**: Basic proxy with domain blocking and traffic logging

#### 2. Anonymous Proxy Server
```bash
python3 anonymous_proxy.py
```
- **Port**: 8080
- **Features**: IP spoofing, user-agent rotation, header anonymization

#### 3. Ultra Anonymous Proxy Server (Recommended)
```bash
python3 ultra_anonymous_proxy.py
```
- **Port**: 8080
- **Features**: All anonymization features + WebRTC blocking + DNS leak protection

## 🔧 Configuration

### Browser Setup

#### Firefox
1. Go to **Settings** → **Network Settings** → **Settings**
2. Select **Manual proxy configuration**
3. Set **HTTP Proxy**: `127.0.0.1` **Port**: `8080`
4. Set **HTTPS Proxy**: `127.0.0.1` **Port**: `8080`
5. Check **Use this proxy server for all protocols**

#### Chrome/Safari (System-wide)
1. **System Preferences** → **Network** → **Advanced** → **Proxies**
2. Check **Web Proxy (HTTP)** and **Secure Web Proxy (HTTPS)**
3. Set both to: `127.0.0.1:8080`

### Configuration Options

Edit the proxy files to customize:

```python
LISTEN_PORT = 8080                    # Proxy server port
MAX_CONNECTIONS = 200                 # Maximum concurrent connections
BLOCKED_DOMAINS = {"facebook.com", "youtube.com"}  # Blocked websites
TIME_BLOCKED = {"youtube.com": (21, 23)}  # Time-based blocking (9PM-11PM)
```

## 🧪 Testing

### Command Line Testing
```bash
# Test basic functionality
curl -x localhost:8080 http://httpbin.org/ip

# Test headers
curl -x localhost:8080 http://httpbin.org/headers

# Test with timeout
curl -x localhost:8080 http://google.com --max-time 10
```

### Expected Results
- **Without Proxy**: Shows your real IP and location
- **With Proxy**: Shows spoofed IP from random countries

## 📊 Proxy Server Comparison

| Feature | Basic Proxy | Anonymous Proxy | Ultra Anonymous |
|---------|-------------|-----------------|-----------------|
| HTTP/HTTPS Support | ✅ | ✅ | ✅ |
| Domain Blocking | ✅ | ✅ | ✅ |
| Traffic Logging | ✅ | ✅ | ✅ |
| IP Spoofing | ❌ | ✅ | ✅ |
| User-Agent Rotation | ❌ | ✅ | ✅ |
| Header Anonymization | ❌ | ✅ | ✅ |
| WebRTC Blocking | ❌ | ❌ | ✅ |
| Multi-country IPs | ❌ | Limited | ✅ |
| Location Spoofing | ❌ | ❌ | ✅ |
| DNS Leak Protection | ❌ | ❌ | ✅ |

## 🔍 How It Works

### Basic Proxy Flow
1. Client connects to proxy server (port 8080)
2. Proxy receives HTTP/HTTPS requests
3. Proxy establishes connection to target server
4. Data is tunneled bidirectionally
5. Traffic is logged and monitored

### Anonymization Process
1. **Request Interception**: Captures all HTTP requests
2. **Header Modification**: Injects fake IP headers and removes identifying information
3. **IP Spoofing**: Adds `X-Forwarded-For`, `X-Real-IP` with random IPs
4. **User-Agent Rotation**: Changes browser signature randomly
5. **Location Spoofing**: Adds fake country/city headers
6. **WebRTC Blocking**: Injects JavaScript to disable WebRTC

### IP Spoofing Example
```
Original Request Headers:
User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)
Host: example.com

Modified Request Headers:
User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/119.0.0.0
Host: example.com
X-Forwarded-For: 8.8.8.8
X-Real-IP: 8.8.8.8
X-Country: US
X-City: New York
X-Anonymous-Proxy: true
```

## 🛡️ Security Features

### Privacy Protection
- **Real IP Masking**: Hides your actual IP address
- **Location Obfuscation**: Randomizes apparent geographic location
- **Browser Fingerprint Randomization**: Changes identifying browser characteristics
- **DNS Leak Prevention**: Routes DNS queries through proxy
- **WebRTC Leak Blocking**: Prevents real IP discovery via WebRTC

### Traffic Control
- **Domain Blacklisting**: Block malicious or unwanted websites
- **Time-based Access Control**: Restrict access during specific hours
- **Bandwidth Monitoring**: Track data usage per client
- **Connection Limits**: Prevent resource exhaustion

## 📈 Monitoring & Logging

### Console Output
```
[INFO] Starting ULTRA Anonymous Proxy Server on port 8080
[SUCCESS] Ultra anonymous proxy server running on port 8080
[DEBUG] Request from 127.0.0.1
[LOG] Visited: example.com (ultra anonymized)
[ANON] Spoofed IP: 8.8.8.8 | Country: US | City: New York
[INFO] Connecting to example.com:443 (ultra anonymized)
```

### Log Types
- **INFO**: Server status and configuration
- **DEBUG**: Connection details and debugging
- **LOG**: Visited domains and traffic
- **ANON**: Anonymization details
- **ERROR**: Connection failures and issues
- **BLOCKED**: Blocked domain attempts

## 🚨 Troubleshooting

### Common Issues

#### Port Already in Use
```bash
# Kill existing proxy processes
pkill -f "python.*proxy"

# Check what's using port 8080
lsof -ti:8080

# Kill specific process
kill <process_id>
```

#### DNS Resolution Errors
- Some sites may show DNS errors due to anonymization
- This is normal behavior for enhanced privacy

#### Browser Not Using Proxy
- Verify proxy settings in browser
- Restart browser after configuration
- Test with `curl` first to confirm proxy works

#### Connection Timeouts
- Some connections may timeout due to anonymization overhead
- Increase timeout values if needed

### Verification Commands
```bash
# Check if proxy is running
ps aux | grep proxy

# Test proxy functionality
curl -x localhost:8080 http://httpbin.org/ip

# Check proxy logs
tail -f proxy_output.log  # If logging to file
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines
- Follow Python PEP 8 style guide
- Add comments for complex logic
- Test with multiple browsers
- Document new features

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚠️ Disclaimer

**Educational Purpose Only**: This proxy server is intended for educational and privacy research purposes. Users are responsible for complying with all applicable laws and regulations in their jurisdiction.

**Not a VPN**: This is a proxy server, not a VPN. For maximum privacy and security, consider using a reputable VPN service.

**No Warranty**: This software is provided "as is" without warranty of any kind.

## 🔗 Related Projects

- [Tor Browser](https://www.torproject.org/) - The Onion Router for anonymous browsing
- [Privoxy](https://www.privoxy.org/) - Privacy-enhancing proxy
- [Squid Proxy](http://www.squid-cache.org/) - Full-featured web proxy cache

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/hs-2428/proxys/issues)
- **Discussions**: [GitHub Discussions](https://github.com/hs-2428/proxys/discussions)
- **Documentation**: This README and inline code comments

## 🎯 Roadmap

- [ ] Web-based dashboard for monitoring
- [ ] Configuration file support
- [ ] SSL/TLS certificate handling
- [ ] Plugin system for custom features
- [ ] Performance optimizations
- [ ] Docker containerization
- [ ] API for remote management

---

**⭐ Star this repository if you find it useful!**

Made with ❤️ for privacy and education
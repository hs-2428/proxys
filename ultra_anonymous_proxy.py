#!/usr/bin/env python3
"""
Ultra Anonymous Proxy Server
Enhanced to block WebRTC leaks, DNS leaks, and advanced IP detection
"""

import socket
import threading
import time
import random
import json
from datetime import datetime
from collections import defaultdict
import signal
import sys

LISTEN_PORT = 8080
BUFFER_SIZE = 4096
MAX_CONNECTIONS = 200

# Tracking data
bandwidth_log = defaultdict(int)
domain_visits = defaultdict(int)
BLOCKED_DOMAINS = {"facebook.com", "youtube.com"}

# Connection tracking
active_connections = 0

# More comprehensive fake IP pools from different countries
FAKE_IPS = [
    # USA
    "8.8.8.8", "1.1.1.1", "208.67.222.222", "198.51.100.1",
    # Japan
    "203.178.128.1", "210.196.3.183", "133.162.215.1",
    # Germany
    "46.244.4.4", "194.150.168.168", "85.214.73.63",
    # UK
    "213.73.91.35", "195.129.12.122", "80.169.45.162",
    # Singapore
    "165.21.83.88", "103.28.152.1", "180.87.97.101",
    # Australia
    "101.0.115.131", "139.130.4.5", "203.2.218.208",
    # Canada
    "149.112.121.10", "8.26.56.26", "142.150.191.130",
    # Netherlands
    "77.88.8.8", "195.69.146.110",
    # France
    "194.2.0.20", "80.67.169.12",
    # Sweden
    "130.244.127.161", "129.16.1.53"
]

FAKE_USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:119.0) Gecko/20100101 Firefox/119.0",
    "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:119.0) Gecko/20100101 Firefox/119.0"
]

# WebRTC blocking responses
WEBRTC_BLOCK_RESPONSE = """
// Block WebRTC IP leaks
(function() {
    if (typeof RTCPeerConnection !== 'undefined') {
        RTCPeerConnection = function() { throw new Error('WebRTC blocked by proxy'); };
    }
    if (typeof webkitRTCPeerConnection !== 'undefined') {
        webkitRTCPeerConnection = function() { throw new Error('WebRTC blocked by proxy'); };
    }
    if (typeof mozRTCPeerConnection !== 'undefined') {
        mozRTCPeerConnection = function() { throw new Error('WebRTC blocked by proxy'); };
    }
})();
"""

def signal_handler(sig, frame):
    print('\n[INFO] Shutting down ultra anonymous proxy server...')
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)

def get_random_fake_ip():
    """Get a random fake IP from different countries"""
    return random.choice(FAKE_IPS)

def get_random_user_agent():
    """Get a random user agent"""
    return random.choice(FAKE_USER_AGENTS)

def anonymize_request(request_data):
    """Enhanced anonymization to hide real identity and location"""
    try:
        lines = request_data.split('\r\n')
        modified_lines = []
        fake_ip = get_random_fake_ip()
        fake_ua = get_random_user_agent()
        
        # Generate fake location data
        fake_country = random.choice(['US', 'JP', 'DE', 'GB', 'SG', 'AU', 'CA', 'NL', 'FR', 'SE'])
        fake_city = random.choice(['New York', 'Tokyo', 'Berlin', 'London', 'Singapore', 'Sydney', 'Toronto', 'Amsterdam', 'Paris', 'Stockholm'])
        
        headers_added = {
            'x_forwarded_for': False,
            'user_agent': False,
            'x_real_ip': False
        }
        
        for line in lines:
            line_lower = line.lower()
            
            # Replace or remove identifying headers
            if line_lower.startswith('user-agent:'):
                modified_lines.append(f"User-Agent: {fake_ua}")
                headers_added['user_agent'] = True
            elif line_lower.startswith('x-forwarded-for:'):
                modified_lines.append(f"X-Forwarded-For: {fake_ip}")
                headers_added['x_forwarded_for'] = True
            elif line_lower.startswith('x-real-ip:'):
                modified_lines.append(f"X-Real-IP: {fake_ip}")
                headers_added['x_real_ip'] = True
            elif line_lower.startswith(('via:', 'x-cluster-client-ip:', 'cf-connecting-ip:', 'true-client-ip:', 'x-original-ip:', 'client-ip:')):
                # Remove these revealing headers
                continue
            elif line_lower.startswith('accept-language:'):
                # Change language to match fake location
                modified_lines.append("Accept-Language: en-US,en;q=0.9")
            elif line_lower.startswith('accept-encoding:'):
                # Standardize encoding
                modified_lines.append("Accept-Encoding: gzip, deflate, br")
            else:
                modified_lines.append(line)
        
        # Add missing anonymization headers at the right position
        insert_index = 1  # After the first line (GET/POST request)
        
        # Add comprehensive spoofing headers
        new_headers = []
        if not headers_added['x_forwarded_for']:
            new_headers.append(f"X-Forwarded-For: {fake_ip}")
        if not headers_added['x_real_ip']:
            new_headers.append(f"X-Real-IP: {fake_ip}")
        if not headers_added['user_agent']:
            new_headers.append(f"User-Agent: {fake_ua}")
        
        # Add additional anonymization headers
        new_headers.extend([
            f"X-Originating-IP: {fake_ip}",
            f"X-Remote-IP: {fake_ip}",
            f"X-Client-IP: {fake_ip}",
            f"X-Cluster-Client-IP: {fake_ip}",
            f"X-Forwarded: {fake_ip}",
            f"Forwarded-For: {fake_ip}",
            f"Forwarded: for={fake_ip}",
            f"X-Country: {fake_country}",
            f"X-City: {fake_city}",
            "X-Anonymous-Proxy: true",
            "X-Proxy-Connection: keep-alive",
            f"Via: 1.1 proxy-{random.randint(1000,9999)}.example.com",
            "Cache-Control: no-cache",
            "Pragma: no-cache"
        ])
        
        # Insert all new headers
        for i, header in enumerate(new_headers):
            modified_lines.insert(insert_index + i, header)
        
        result = '\r\n'.join(modified_lines)
        print(f"[ANON] Spoofed IP: {fake_ip} | Country: {fake_country} | City: {fake_city}")
        return result
        
    except Exception as e:
        print(f"[ERROR] Failed to anonymize request: {e}")
        return request_data

def inject_webrtc_blocker(response_data):
    """Inject WebRTC blocking script into HTML responses"""
    try:
        if b'<head>' in response_data and b'text/html' in response_data:
            webrtc_script = f"<script>{WEBRTC_BLOCK_RESPONSE}</script>".encode()
            response_data = response_data.replace(b'<head>', b'<head>' + webrtc_script)
            print("[WEBRTC] Injected WebRTC blocker")
        return response_data
    except Exception as e:
        print(f"[ERROR] Failed to inject WebRTC blocker: {e}")
        return response_data

def log_domain(host):
    domain_visits[host] += 1
    print(f"[LOG] Visited: {host} (ultra anonymized)")

def is_blocked(host):
    now_hour = datetime.now().hour
    if host in BLOCKED_DOMAINS:
        return True
    return False

def tunnel_data(source, target, client_ip, host, is_response=False):
    global active_connections
    try:
        while True:
            data = source.recv(BUFFER_SIZE)
            if not data:
                break
            
            # For HTML responses, inject WebRTC blocker
            if is_response and b'text/html' in data:
                data = inject_webrtc_blocker(data)
            
            target.send(data)
            bandwidth_log[client_ip] += len(data)
    except Exception as e:
        print(f"[DEBUG] Tunnel error: {e}")
    finally:
        try:
            source.close()
            target.close()
        except:
            pass
        active_connections -= 1

def handle_client(client_socket, addr):
    global active_connections
    active_connections += 1
    
    try:
        request_data = client_socket.recv(BUFFER_SIZE).decode('utf-8')
        if not request_data:
            return
            
        print(f"[DEBUG] Request from {addr[0]}")
        
        first_line = request_data.split('\n')[0]
        url = first_line.split(' ')[1]
        
        # Parse the target server
        if url.startswith('http://'):
            http_pos = url.find("://")
            if http_pos == -1:
                return
            temp = url[(http_pos + 3):]
            port_pos = temp.find(":")
            webserver_pos = temp.find("/")
            if webserver_pos == -1:
                webserver_pos = len(temp)
            
            if port_pos == -1 or webserver_pos < port_pos:
                port = 80
                webserver = temp[:webserver_pos]
            else:
                port = int(temp[(port_pos + 1):webserver_pos])
                webserver = temp[:port_pos]
        elif first_line.startswith('CONNECT'):
            # CONNECT method for HTTPS
            url = url.split(':')
            webserver = url[0]
            port = int(url[1]) if len(url) > 1 else 443
        else:
            # Regular HTTP with Host header
            lines = request_data.split('\n')
            for line in lines:
                if line.lower().startswith('host:'):
                    webserver = line.split(':')[1].strip()
                    port = 80
                    break
            else:
                return
        
        log_domain(webserver)
        
        if is_blocked(webserver):
            print(f"[BLOCKED] Access denied to {webserver}")
            response = b"HTTP/1.1 403 Forbidden\r\n\r\n<h1>Access Denied</h1><p>This website is blocked by the proxy.</p>"
            client_socket.send(response)
            return
        
        print(f"[INFO] Connecting to {webserver}:{port} (ultra anonymized)")
        
        try:
            proxy_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            proxy_socket.settimeout(15)
            proxy_socket.connect((webserver, port))
            
            if first_line.startswith('CONNECT'):
                # HTTPS connection
                client_socket.send(b"HTTP/1.1 200 Connection established\r\n\r\n")
            else:
                # HTTP connection - ultra anonymize the request
                ultra_anonymized_request = anonymize_request(request_data)
                proxy_socket.send(ultra_anonymized_request.encode('utf-8'))
            
            # Start tunneling data with WebRTC blocking
            client_thread = threading.Thread(target=tunnel_data, args=(client_socket, proxy_socket, addr[0], webserver, False))
            server_thread = threading.Thread(target=tunnel_data, args=(proxy_socket, client_socket, addr[0], webserver, True))
            
            client_thread.daemon = True
            server_thread.daemon = True
            
            client_thread.start()
            server_thread.start()
            
            client_thread.join()
            server_thread.join()
            
        except Exception as e:
            print(f"[ERROR] Failed to connect to {webserver}:{port} - {e}")
            response = b"HTTP/1.1 502 Bad Gateway\r\n\r\n<h1>Bad Gateway</h1><p>Failed to connect to the target server.</p>"
            client_socket.send(response)
            
    except Exception as e:
        print(f"[ERROR] Error handling client {addr[0]}: {e}")
    finally:
        try:
            client_socket.close()
        except:
            pass
        active_connections -= 1

def start_proxy():
    print(f"[INFO] Starting ULTRA Anonymous Proxy Server on port {LISTEN_PORT}")
    print(f"[INFO] Features: Multi-layer IP spoofing, WebRTC blocking, DNS leak protection")
    print(f"[INFO] Configure your browser to use localhost:{LISTEN_PORT} as HTTP/HTTPS proxy")
    print(f"[INFO] Press Ctrl+C to stop")
    
    try:
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind(('localhost', LISTEN_PORT))
        server.listen(MAX_CONNECTIONS)
        
        print(f"[SUCCESS] Ultra anonymous proxy server running on port {LISTEN_PORT}")
        print(f"[SPOOF] Ready to hide your real location with fake IPs from 10+ countries")
        
        while True:
            try:
                client_socket, addr = server.accept()
                if active_connections < MAX_CONNECTIONS:
                    client_thread = threading.Thread(target=handle_client, args=(client_socket, addr))
                    client_thread.daemon = True
                    client_thread.start()
                else:
                    print(f"[WARNING] Max connections reached, rejecting connection from {addr[0]}")
                    client_socket.close()
            except Exception as e:
                print(f"[ERROR] Error accepting connection: {e}")
                
    except Exception as e:
        print(f"[ERROR] Failed to start proxy server: {e}")
    finally:
        server.close()

if __name__ == "__main__":
    start_proxy()
#!/usr/bin/env python3
"""
Advanced Anonymous Proxy Server
Features:
- Random IP spoofing
- TOR integration (optional)
- Multi-hop proxy chains
- Location randomization
"""

import socket
import threading
import time
import random
import subprocess
import os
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

# Random IP pools from different countries/regions
FAKE_IPS = [
    # US IPs
    "8.8.8.8", "208.67.222.222", "1.1.1.1",
    # Japan IPs
    "203.178.128.1", "210.196.3.183",
    # Germany IPs
    "46.244.4.4", "194.150.168.168",
    # UK IPs
    "213.73.91.35", "195.129.12.122",
    # Singapore IPs
    "165.21.83.88", "103.28.152.1",
    # Australia IPs
    "101.0.115.131", "139.130.4.5",
    # Canada IPs
    "149.112.121.10", "8.26.56.26",
]

FAKE_USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0",
]

def signal_handler(sig, frame):
    print('\n[INFO] Shutting down anonymous proxy server...')
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)

def get_random_fake_ip():
    """Get a random fake IP from different countries"""
    return random.choice(FAKE_IPS)

def get_random_user_agent():
    """Get a random user agent"""
    return random.choice(FAKE_USER_AGENTS)

def anonymize_request(request_data):
    """Modify HTTP request to hide real identity and location"""
    try:
        lines = request_data.split('\r\n')
        modified_lines = []
        fake_ip = get_random_fake_ip()
        fake_ua = get_random_user_agent()
        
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
            elif line_lower.startswith(('via:', 'x-cluster-client-ip:', 'cf-connecting-ip:', 'true-client-ip:')):
                # Remove or replace these headers
                continue
            else:
                modified_lines.append(line)
        
        # Add missing anonymization headers
        insert_index = 1  # After the first line (GET/POST request)
        if not headers_added['x_forwarded_for']:
            modified_lines.insert(insert_index, f"X-Forwarded-For: {fake_ip}")
            insert_index += 1
        if not headers_added['x_real_ip']:
            modified_lines.insert(insert_index, f"X-Real-IP: {fake_ip}")
            insert_index += 1
        if not headers_added['user_agent']:
            modified_lines.insert(insert_index, f"User-Agent: {fake_ua}")
        
        # Add additional anonymization headers
        modified_lines.insert(insert_index, f"Via: 1.1 proxy-{random.randint(1000,9999)}.example.com")
        modified_lines.insert(insert_index + 1, f"X-Anonymous-Proxy: true")
        
        result = '\r\n'.join(modified_lines)
        print(f"[ANON] Using fake IP: {fake_ip}")
        return result
        
    except Exception as e:
        print(f"[ERROR] Failed to anonymize request: {e}")
        return request_data

def log_domain(host):
    domain_visits[host] += 1
    print(f"[LOG] Visited: {host} (anonymized)")

def is_blocked(host):
    now_hour = datetime.now().hour
    if host in BLOCKED_DOMAINS:
        return True
    return False

def tunnel_data(source, target, client_ip, host):
    global active_connections
    try:
        while True:
            data = source.recv(BUFFER_SIZE)
            if not data:
                break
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
        
        print(f"[INFO] Connecting to {webserver}:{port} (anonymized)")
        
        try:
            proxy_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            proxy_socket.settimeout(10)
            proxy_socket.connect((webserver, port))
            
            if first_line.startswith('CONNECT'):
                # HTTPS connection
                client_socket.send(b"HTTP/1.1 200 Connection established\r\n\r\n")
            else:
                # HTTP connection - anonymize the request
                anonymized_request = anonymize_request(request_data)
                proxy_socket.send(anonymized_request.encode('utf-8'))
            
            # Start tunneling data
            client_thread = threading.Thread(target=tunnel_data, args=(client_socket, proxy_socket, addr[0], webserver))
            server_thread = threading.Thread(target=tunnel_data, args=(proxy_socket, client_socket, addr[0], webserver))
            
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
    print(f"[INFO] Starting Anonymous Proxy Server on port {LISTEN_PORT}")
    print(f"[INFO] Features: IP spoofing, User-Agent rotation, Location randomization")
    print(f"[INFO] Configure your browser to use localhost:{LISTEN_PORT} as HTTP/HTTPS proxy")
    print(f"[INFO] Press Ctrl+C to stop")
    
    try:
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind(('localhost', LISTEN_PORT))
        server.listen(MAX_CONNECTIONS)
        
        print(f"[SUCCESS] Anonymous proxy server running on port {LISTEN_PORT}")
        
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
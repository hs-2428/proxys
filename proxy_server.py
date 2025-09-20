import socket
import threading
import time
from datetime import datetime
from collections import defaultdict, Counter
import smtplib
from email.mime.text import MIMEText
import traceback

LISTEN_PORT = 9999
BUFFER_SIZE = 8192

# Tracking data
bandwidth_log = defaultdict(int)
domain_visits = defaultdict(int)
BLOCKED_DOMAINS = {"facebook.com", "youtube.com"}
TIME_BLOCKED = {"youtube.com": (21, 23)}  # block from 9PM to 11PM

# Email settings
EMAIL_ALERTS = True
EMAIL_TO = "you@example.com"
EMAIL_FROM = "proxy@example.com"
SMTP_SERVER = "localhost"
SMTP_PORT = 25

def send_email_alert(subject, message):
    if not EMAIL_ALERTS:
        return
    try:
        msg = MIMEText(message)
        msg['Subject'] = subject
        msg['From'] = EMAIL_FROM
        msg['To'] = EMAIL_TO
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.sendmail(EMAIL_FROM, [EMAIL_TO], msg.as_string())
    except Exception as e:
        print(f"[Email Error] {e}")

def detect_anomaly(ip, size):
    if size > 5_000_000:
        msg = f"Anomaly: Large data transfer from {ip} ({size} bytes)"
        print("[ALERT]", msg)
        send_email_alert("Proxy Alert", msg)

def log_domain(host):
    domain_visits[host] += 1

def update_bandwidth(ip, size):
    bandwidth_log[ip] += size
    detect_anomaly(ip, size)

def is_blocked(host):
    now_hour = datetime.now().hour
    if host in BLOCKED_DOMAINS:
        if host in TIME_BLOCKED:
            start, end = TIME_BLOCKED[host]
            if start <= now_hour <= end:
                return True
        return True
    return False

def tunnel_data(source, target, client_ip, host):
    try:
        while True:
            data = source.recv(BUFFER_SIZE)
            if not data:
                break
            target.sendall(data)
            update_bandwidth(client_ip, len(data))
    except:
        pass
    source.close()
    target.close()

def handle_client(client_socket, addr):
    try:
        request_line = client_socket.recv(BUFFER_SIZE).decode(errors='ignore')
        if not request_line:
            client_socket.close()
            return

        if request_line.startswith("CONNECT"):
            host_port = request_line.split(" ")[1]
            if ":" in host_port:
                host, port = host_port.split(":", 1)
                port = int(port)
            else:
                host = host_port
                port = 443  # Default HTTPS port
        else:
            # Parse HTTP request for Host header
            lines = request_line.split('\n')
            host = None
            for line in lines:
                if line.lower().startswith('host:'):
                    host = line.split(':', 1)[1].strip()
                    break
            if not host:
                print(f"[ERROR] Could not extract host from request")
                client_socket.close()
                return
            port = 80

        log_domain(host)
        if is_blocked(host):
            print(f"[BLOCKED] {host}")
            client_socket.sendall(b"HTTP/1.1 403 Forbidden\r\n\r\nBlocked by proxy.")
            client_socket.close()
            return

        remote = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        remote.connect((host, port))
        if request_line.startswith("CONNECT"):
            client_socket.sendall(b"HTTP/1.1 200 Connection established\r\n\r\n")
        else:
            remote.sendall(request_line.encode())

        threading.Thread(target=tunnel_data, args=(client_socket, remote, addr[0], host)).start()
        threading.Thread(target=tunnel_data, args=(remote, client_socket, addr[0], host)).start()
    except Exception as e:
        traceback.print_exc()
        client_socket.close()

def start_proxy():
    while True:
        try:
            server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            server.bind(("0.0.0.0", LISTEN_PORT))
            server.listen(100)
            print(f"[*] Proxy running on port {LISTEN_PORT}")
            while True:
                client, addr = server.accept()
                threading.Thread(target=handle_client, args=(client, addr)).start()
        except Exception as e:
            print(f"[CRASH] Restarting due to error: {e}")
            time.sleep(5)

if __name__ == "__main__":
    start_proxy()
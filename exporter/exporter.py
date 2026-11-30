import os
import subprocess
from http.server import BaseHTTPRequestHandler, HTTPServer

HOST = os.getenv("SAP_HOST", "10.0.0.10")
USER = os.getenv("SAP_USER", "sidadm")
PASS = os.getenv("SAP_PASS", "your_password_here")
PORT = int(os.getenv("EXPORTER_PORT", "9669"))

def collect_metrics():
    cmd = (
        "cat /proc/net/dev; "
        "echo '---PORTS---'; "
        "/usr/sbin/ss -tan state established | awk '{print $3}' | awk -F: '{print $NF}' | "
        "grep -E '^(3[0-9]{4}|80[0-9]{2}|443|22)$' | sort | uniq -c"
    )
    ssh_cmd = [
        "sshpass", "-p", PASS,
        "ssh",
        "-o", "StrictHostKeyChecking=no",
        "-o", "ConnectTimeout=10",
        "-o", "ControlMaster=auto",
        "-o", "ControlPath=/tmp/ssh-%r@%h:%p",
        "-o", "ControlPersist=5m",
        f"{USER}@{HOST}", cmd
    ]
    result = subprocess.run(ssh_cmd, capture_output=True, text=True, timeout=14)
    lines = result.stdout.splitlines()

    metrics = []
    section = "net"
    for line in lines:
        if "---PORTS---" in line:
            section = "ports"
            continue
        if section == "net" and ":" in line:
            iface, data = line.split(":", 1)
            iface = iface.strip()
            cols = data.split()
            rx_bytes, rx_packets = cols[0], cols[1]
            tx_bytes, tx_packets = cols[8], cols[9]
            metrics.append(f'sap_net_rx_bytes_total{{iface="{iface}"}} {rx_bytes}')
            metrics.append(f'sap_net_tx_bytes_total{{iface="{iface}"}} {tx_bytes}')
            metrics.append(f'sap_net_rx_packets_total{{iface="{iface}"}} {rx_packets}')
            metrics.append(f'sap_net_tx_packets_total{{iface="{iface}"}} {tx_packets}')
        elif section == "ports" and line.strip():
            parts = line.strip().split()
            if len(parts) == 2:
                count, port = parts
                metrics.append(f'sap_active_tcp_connections{{port="{port}"}} {count}')

    return "\n".join(metrics) + "\n"

class MetricsHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/metrics":
            try:
                body = collect_metrics().encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/plain; version=0.0.4")
                self.end_headers()
                self.wfile.write(body)
            except Exception as e:
                self.send_response(500)
                self.end_headers()
                self.wfile.write(str(e).encode("utf-8"))

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", PORT), MetricsHandler).serve_forever()

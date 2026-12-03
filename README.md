# Agentless SAP HANA Network & Session Telemetry Pipeline

A lightweight, containerized observability stack designed to monitor real time network throughput and active database session concurrency on a production SAP HANA server without installing third party agents on the database host.

## Architecture
![SAP HANA Grafana Dashboard](DASHBOARD Preview.png)

```mermaid
flowchart LR
    subgraph Prod["Production Environment"]
        HANA["SAP HANA Server\n(/proc/net/dev & ss)"]
    end

    subgraph MonVM["Monitoring VM (Proxmox VE / Docker: monitor-net)"]
        EXP["sap-ssh-exporter\n(Python HTTP :9669)"]
        PROM["Prometheus TSDB\n(Scrapes every 15s :9090)"]
        GRAF["Grafana Dashboard\n(Live Telemetry :3000)"]
    end

    ADMIN["IT Infrastructure Engineer\n(Browser UI)"]

    HANA <-->|"Persistent SSH\n(ControlMaster)"| EXP
    EXP -->|"HTTP /metrics\n(PromQL Format)"| PROM
    PROM -->|"PromQL Queries\n(rate / last_over_time)"| GRAF
    GRAF -->|"HTTP / HTTPS"| ADMIN
```

## Key Engineering Highlights
* **Agentless Telemetry Collection:** Uses a custom Python HTTP exporter (`sap-ssh-exporter`) executing `ss` and reading `/proc/net/dev` over SSH to track RX/TX bandwidth, packet rates, and `ESTABLISHED` TCP connection pools across SAP HANA SQL (`30015`), SystemDB (`30000`), and web service ports without modifying the production OS.
* **Low Overhead SSH Multiplexing:** Implements OpenSSH `ControlMaster` connection persistence to reuse an authenticated socket across 15 second scrape cycles, reducing collection latency to sub 200ms and preventing handshake CPU overhead.
* **Containerized Stack:** Runs the custom exporter, Prometheus, and Grafana on an isolated Docker bridge network (`monitor-net`) hosted on a lightweight Linux VM in Proxmox VE.
* **Operational Visibility:** Uses PromQL `rate()` and `last_over_time()` queries in Grafana to separate baseline SAP application server connection pools from sudden user concurrency spikes or bandwidth bottlenecks.

## Quick Start

1. **Configure Environment Variables:**
   Create a `.env` file in the root directory (excluded from Git via `.gitignore`):
   ```env
   SAP_HOST=10.0.0.10
   SAP_USER=sidadm
   SAP_PASS=your_password_here
   ```

2. **Launch the Stack:**
   ```bash
   docker compose up -d
   ```

3. **Access the Interfaces:**
   * **Exporter Metrics:** `http://<MONITOR_VM_IP>:9669/metrics`
   * **Prometheus UI:** `http://<MONITOR_VM_IP>:9090`
   * **Grafana Dashboard:** `http://<MONITOR_VM_IP>:3000` (import `grafana/sap-hana-dashboard.json`)

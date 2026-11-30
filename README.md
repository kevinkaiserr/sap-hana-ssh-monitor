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
    GRAF -->|"HTTPS / HTTP"| ADMIN

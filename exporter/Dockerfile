FROM python:3.11-slim
RUN apt-get update && apt-get install -y openssh-client sshpass && rm -rf /var/lib/apt/lists/*
COPY exporter.py /exporter.py
CMD ["python", "/exporter.py"]

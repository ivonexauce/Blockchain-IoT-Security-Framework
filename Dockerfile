FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    gcc \
    libssl-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --timeout 300 --retries 5 --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["python", "iot_simulator/device_factory.py"]

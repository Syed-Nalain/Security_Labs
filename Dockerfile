FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .
COPY templates templates
COPY static static
COPY config config

ENV OLLAMA_HOST=http://host.docker.internal:11434

EXPOSE 5050

CMD ["python", "app.py"]

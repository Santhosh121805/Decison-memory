FROM python:3.11-slim

WORKDIR /app

# Copy requirements
COPY requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
COPY ../backend/models.py ./models.py
COPY ../backend/config.py ./config.py

CMD ["python", "assumption_watcher.py"]

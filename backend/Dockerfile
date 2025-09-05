FROM python:3.11-slim
WORKDIR /app

RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Install deps first for cache stability
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Then copy the app
COPY . /app

ENV FLASK_APP=app.py
ENV PYTHONUNBUFFERED=1
EXPOSE 5050
CMD ["python", "app.py"]
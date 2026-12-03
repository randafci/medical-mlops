# Step 5 of deployment: package the app into a container that runs the same everywhere.
FROM python:3.11-slim
WORKDIR /app

# install dependencies first (Docker caches this layer)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# copy the code + the trained model
COPY . .

# Cloud Run sends traffic to the port in $PORT (default 8080)
ENV PORT=8080
CMD exec uvicorn app:app --host 0.0.0.0 --port ${PORT}

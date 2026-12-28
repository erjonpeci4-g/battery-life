# Rebuilds the main result from the two saved tables:  docker build -t battery-life . && docker run --rm --cpus 3 --memory 2500m battery-life
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*
WORKDIR /work
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["python", "-W", "ignore", "rebuild.py"]

# Backend (FastAPI + Chroma)
FROM python:3.10.18

WORKDIR /app

# Install system dependencies if needed
RUN apt-get update && apt-get install -y build-essential

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy app
COPY . .

# Expose FastAPI port
EXPOSE 8000

# Start FastAPI
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

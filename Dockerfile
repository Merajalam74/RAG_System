FROM python:3.10-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY . .

# Expose port 8080 (standard for Fly.io)
EXPOSE 8080

# Start FastAPI via Uvicorn
CMD ["uvicorn", "api.app:app", "--host", "0.0.0.0", "--port", "8080"]
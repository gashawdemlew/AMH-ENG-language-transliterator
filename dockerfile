# Use an official Python runtime as a parent image
FROM python:3.9-slim

# Set the working directory inside the container
WORKDIR /app

# Install system dependencies required for 'python-levenshtein' (used by fuzzywuzzy)
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        gcc \
        python3-dev \
        build-essential && \
    rm -rf /var/lib/apt/lists/*

# Copy the requirements file
COPY requirements.txt .

# Install Python packages
RUN pip install --no-cache-dir -r requirements.txt

# Remove build dependencies to reduce image size
RUN apt-get purge -y build-essential python3-dev gcc && \
    apt-get autoremove -y && \
    rm -rf /var/lib/apt/lists/*

# Copy application source code
COPY app/main.py .
COPY app/fidel_map_data.py .

# Expose FastAPI port
EXPOSE 8015

# Run the app
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8015"]
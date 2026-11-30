# Start from an official, small Python image
FROM python:3.14-slim

# Work inside a folder called /app in the container
WORKDIR /app

# Copy the library list first and install the libraries
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy our code into the container
COPY main.py .

# The service listens on port 8000
EXPOSE 8000

# Start the service when the container starts
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
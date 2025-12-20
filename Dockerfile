FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Expose port 443
EXPOSE 443

# Command to run the application
CMD ["python", "app.py"]

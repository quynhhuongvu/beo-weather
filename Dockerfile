FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY *.py .

# servers.json (who gets a morning post) lives here, outside the container
ENV DATA_DIR=/app/data
VOLUME /app/data

CMD ["python", "-u", "bot.py"]

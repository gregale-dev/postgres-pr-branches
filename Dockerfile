FROM python:3.12-slim-bookworm
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY server.py seed.py ./
USER 65532:65532
EXPOSE 8080
CMD ["python", "/app/server.py"]

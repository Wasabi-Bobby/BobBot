FROM python:3.12-slim
RUN pip install --no-cache-dir "mcp" "uvicorn" "httpx"
RUN useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin mcp
COPY server.py /app/server.py
USER 10001
EXPOSE 8000
ENTRYPOINT ["python", "-I", "/app/server.py"]

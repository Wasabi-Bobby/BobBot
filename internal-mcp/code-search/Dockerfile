# Build this on a build machine that has internet (or an internal PyPI mirror),
# then push the image to an internal registry. The RUNNING container never
# needs internet. In production, pin the base image by digest:
#   FROM python:3.12-slim@sha256:<digest>
FROM python:3.12-slim

# Pin exact versions you have reviewed (fill in after testing), e.g. mcp==1.x.y
RUN pip install --no-cache-dir "mcp" "uvicorn"

# Unprivileged user; the app files are owned by root so the app can't modify itself.
RUN useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin mcp
COPY server.py /app/server.py

USER 10001
EXPOSE 8000
# -I: isolated mode, ignores PYTHON* env vars and the current directory on sys.path
ENTRYPOINT ["python", "-I", "/app/server.py"]

FROM python:3.13-slim
WORKDIR /app
ENV PYTHONNOUSERSITE=1

COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY main.py .

EXPOSE 8088
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8088/readiness', timeout=5)"
CMD ["python", "main.py"]

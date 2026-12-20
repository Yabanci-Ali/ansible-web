FROM python:3.12-slim
ARG COMMIT=onbekend
ARG VERSION=0.0.0
ENV APP_COMMIT=$COMMIT APP_VERSION=$VERSION
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
COPY templates/ templates/
RUN useradd --create-home panda
USER panda
EXPOSE 8000
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]

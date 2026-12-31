FROM docker.io/library/python:3.13-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn uvicorn
COPY . .
RUN if [ -f manage.py ]; then python manage.py collectstatic --noinput || true; fi; \
    useradd --uid 1000 --no-create-home app && chown -R app /app
USER app
EXPOSE 8080
CMD ["sh", "-c", "sh .teranga-demarrage"]

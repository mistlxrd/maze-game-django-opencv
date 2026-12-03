FROM python:3.14-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /api
COPY requirements.txt /api/
RUN pip install --no-cache-dir -r requirements.txt
COPY . /api
# migrate + personajes + servidor: con un solo "docker compose up" el juego queda listo
CMD ["sh", "-c", "python manage.py migrate --noinput && python poblar_personajes.py && python manage.py runserver 0.0.0.0:8000"]

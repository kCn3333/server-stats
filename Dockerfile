FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV HOST_ROOT=/host
ENV PROCFS_PATH=/host/proc

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

#RUN useradd -m myuser
#USER myuser

COPY app ./app
RUN --mount=type=bind,source=tests,target=/app/tests python -m unittest discover -s tests

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

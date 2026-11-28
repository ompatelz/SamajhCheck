FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt \
    && useradd --create-home learner \
    && mkdir -p /data \
    && chown learner:learner /app /data
COPY --chown=learner:learner . .
ENV SAMJ_DB_PATH=/data/sessions.sqlite3
USER learner
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]

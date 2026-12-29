FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY services/api ./services/api
ENV PYTHONPATH=/app/services/api HR_RESUME_DB=/data/hr-resume.sqlite3
RUN mkdir -p /data
EXPOSE 8000
CMD ["uvicorn", "hrresume.main:app", "--host", "0.0.0.0", "--port", "8000"]

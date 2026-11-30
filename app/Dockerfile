FROM python:3.12-slim

RUN addgroup --system app && adduser --system --ingroup app app
WORKDIR /app
COPY app.py .
USER app
EXPOSE 8080
ENV PYTHONUNBUFFERED=1
CMD ["python", "app.py"]

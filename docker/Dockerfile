
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt
COPY edge_monitor /app/edge_monitor
ENV PYTHONUNBUFFERED=1
CMD ["python","-m","edge_monitor.monitor"]

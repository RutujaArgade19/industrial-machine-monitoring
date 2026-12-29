FROM python:3.12-slim
WORKDIR /app
COPY *.whl /tmp/
RUN pip install --no-index /tmp/*.whl
COPY *.py .
CMD ["python","-u","collector.py"]

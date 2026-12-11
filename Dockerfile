FROM python:3.12-slim

WORKDIR /app
ENV PYTHONPATH=/app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/
COPY tests/ ./tests/
COPY data/sample_data.xlsx ./data/sample_data.xlsx

CMD ["sh", "-c", "python -m pytest && python src/cleaning_pipeline.py"]

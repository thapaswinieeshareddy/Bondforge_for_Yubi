FROM python:3.12.8-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY pyproject.toml .
COPY src ./src
COPY web ./web
RUN pip install --no-cache-dir --no-deps -e .
EXPOSE 8000
CMD ["python", "-m", "bondforge"]

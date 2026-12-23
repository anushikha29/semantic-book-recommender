#Stage 1
FROM python:3.11 AS builder

WORKDIR /app

RUN pip install --upgrade pip build

COPY requirements.txt .

# CPU-only PyTorch keeps the CUDA libraries out of the image
RUN pip wheel --no-cache-dir --wheel-dir /wheels \
    --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.txt


# Stage 2
FROM python:3.11-slim

WORKDIR /app

COPY --from=builder /wheels /wheels

RUN pip install --no-cache-dir /wheels/*

COPY --from=builder /usr/local/bin/ /usr/local/bin/

COPY . .

CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0"]
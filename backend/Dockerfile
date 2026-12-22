# Compose 后端镜像。依赖 Python 和项目的后端依赖清单。
FROM python:3.13-slim
WORKDIR /srv
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000

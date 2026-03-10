FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .

# Dòng mới được thêm vào để hỗ trợ cài mysqlclient
RUN apt-get update && apt-get install -y pkg-config default-libmysqlclient-dev build-essential

RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
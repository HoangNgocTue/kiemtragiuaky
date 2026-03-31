FROM python:3.10

WORKDIR /app
COPY . .

RUN pip install --upgrade pip \
 && pip install --default-timeout=100 \
    -i https://pypi.org/simple \
    flask flask-cors mysql-connector-python

CMD ["python", "app.py"]
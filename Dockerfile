FROM python:3.10

RUN apt-get update && apt-get install -y g++

WORKDIR /app

COPY . .

RUN pip install -r requirements.txt

CMD ["gunicorn", "-b", "0.0.0.0:3000", "app:app"]
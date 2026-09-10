FROM python:3.11.0
WORKDIR /app
COPY requirements.txt .
COPY . .
RUN python -m pip install -r requirements.txt --no-cache-dir
CMD [ "gunicorn", "-b", "0.0.0.0:8000",  "foodgram.wsgi"]

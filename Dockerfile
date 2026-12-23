FROM python:3.10-slim-bookworm

RUN apt update && apt upgrade -y
RUN apt install git -y
COPY requirements.txt /requirements.txt

RUN cd /
RUN pip3 install -U pip && pip3 install -U -r requirements.txt
RUN mkdir /Shadow-XForward
WORKDIR /Shadow-XForward
COPY . /Shadow-XForward
CMD gunicorn app:app & python3 main.py

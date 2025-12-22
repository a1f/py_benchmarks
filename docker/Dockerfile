# syntax=docker/dockerfile:1.7

ARG PYTHON_IMAGE=python:3.12-slim

FROM ${PYTHON_IMAGE}

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONHASHSEED=0

WORKDIR /repo

COPY requirements.txt /repo/requirements.txt
RUN python -m pip install --upgrade pip && pip install -r /repo/requirements.txt

COPY . /repo

ENTRYPOINT ["python", "-m", "bench"]
CMD ["cpu"]


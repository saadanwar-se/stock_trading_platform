SHELL := /bin/bash
PROJECT_DIR := $(shell pwd)

.PHONY: install run worker beat flower test format lint coverage migrate makemigrations

install:
	poetry install

run:
	poetry run python src/manage.py runserver 0.0.0.0:8000

worker:
	poetry run celery -A config.celery:celery_app worker -l INFO

beat:
	poetry run celery -A config.celery:celery_app beat -l INFO

flower:
	poetry run celery -A config.celery:celery_app flower --port=5555

test:
	poetry run pytest

coverage:
	poetry run pytest --cov=src --cov-report=xml

lint:
	poetry run ruff check src tests
	poetry run mypy src

format:
	poetry run black src tests


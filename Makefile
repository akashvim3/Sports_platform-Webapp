.PHONY: help install migrate run test clean docker-up docker-down

help:
\t@echo "Available commands:"
\t@echo "  install       - Install dependencies"
\t@echo "  migrate       - Run database migrations"
\t@echo "  run           - Run development server"
\t@echo "  test          - Run tests"
\t@echo "  clean         - Remove Python cache files"
\t@echo "  docker-up     - Start Docker containers"
\t@echo "  docker-down   - Stop Docker containers"
\t@echo "  docker-logs   - Show Docker logs"
\t@echo "  superuser     - Create Django superuser"
\t@echo "  shell         - Open Django shell"
\t@echo "  collectstatic - Collect static files"

install:
\tpip install -r requirements.txt

migrate:
\python manage.py makemigrations
\python manage.py migrate

run:
\python manage.py runserver

test:
\python manage.py test

clean:
\find . -type f -name '*.pyc' -delete
\find . -type d -name '__pycache__' -delete
\find . -type d -name '.pytest_cache' -exec rm -rf {} +
\find . -type f -name '.coverage' -delete
\find . -type d -name 'htmlcov' -exec rm -rf {} +

docker-up:
\docker-compose up -d

docker-down:
\docker-compose down

docker-logs:
\docker-compose logs -f

docker-build:
\docker-compose build

superuser:
\python manage.py createsuperuser

shell:
\python manage.py shell

collectstatic:
\python manage.py collectstatic --noinput

celery-worker:
\celery -A sports_platform worker -l info

celery-beat:
\celery -A sports_platform beat -l info

lint:
\flake8 core/ chatbot/ sports_platform/
\black --check core/ chatbot/ sports_platform/

format:
\black core/ chatbot/ sports_platform/
\sort core/ chatbot/ sports_platform/

FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app
COPY requirements.in requirements-deploy.txt ./
RUN pip install -r requirements.in -r requirements-deploy.txt
RUN groupadd -g 10001 lostshadows && useradd -u 10001 -g 10001 -m lostshadows
COPY --chown=10001:10001 manage.py ./
COPY --chown=10001:10001 lost_shadows/ lost_shadows/
COPY --chown=10001:10001 engine/ engine/
COPY --chown=10001:10001 game/ game/
COPY --chown=10001:10001 docs/ docs/
COPY --chown=10001:10001 scripts/ scripts/
RUN mkdir -p /app/private_assets/music /app/staticfiles /data && chown -R 10001:10001 /app /data
USER 10001:10001
RUN python manage.py collectstatic --noinput
EXPOSE 8000
CMD ["gunicorn", "lost_shadows.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "1", "--threads", "4", "--timeout", "60", "--access-logfile", "-", "--error-logfile", "-"]

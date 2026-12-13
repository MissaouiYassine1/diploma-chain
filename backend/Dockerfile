# Image backend : base commune, cible "test" (pytest) et cible "runtime" (API, par défaut).
FROM python:3.12-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1
RUN useradd -m -u 1000 app
WORKDIR /srv
COPY requirements.txt /srv/requirements.txt
RUN pip install -r /srv/requirements.txt
# Le dossier backend est copié sous /srv/backend : les imports sont "backend.app..."
COPY . /srv/backend

# Cible de test : dépendances de développement, exécution de pytest
FROM base AS test
COPY requirements-dev.txt /srv/requirements-dev.txt
RUN pip install -r /srv/requirements-dev.txt
WORKDIR /srv/backend
CMD ["pytest", "-m", "not integration"]

# Cible d'exécution (dernière étape = image construite par défaut)
FROM base AS runtime
USER app
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3).status == 200 else 1)"
WORKDIR /srv
CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]

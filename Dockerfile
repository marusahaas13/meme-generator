# Uradna osnovna slika Python
FROM python:3.12-slim

# Okoljske spremenljivke
ENV PORT=5000 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    RUNNING_IN_DOCKER=1

# Delovni direktorij v kontejnerju
WORKDIR /app

# Sistemska odvisnost: pisava za tekst na memih
RUN apt-get update \
    && apt-get install -y --no-install-recommends fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

# Python odvisnosti (najprej requirements zaradi predpomnjenja plasti)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Kopiranje izvorne kode
COPY . .

# Port, na katerem posluša aplikacija
EXPOSE 5000

# Zagon aplikacije
CMD ["python", "app.py"]

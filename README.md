# Meme Generator 🐳

Spletna aplikacija za izdelavo memov v klasičnem formatu (zgornji in spodnji tekst), zapakirana v Docker.

- **Jezik:** Python 3.12
- **Spletni okvir:** Flask
- **Obdelava slik:** Pillow
- **Okolje:** Docker (osnovna slika `python:3.12-slim`)

## Funkcionalnosti

- nalaganje slike prek HTML obrazca (PNG, JPG, GIF, WEBP, BMP, največ 10 MB),
- vnos zgornjega in spodnjega teksta,
- generiranje nove slike s tekstom (bela pisava s črno obrobo, samodejno prelamljanje in pomanjšanje),
- prikaz mema v brskalniku in prenos PNG datoteke,
- pasica na vrhu strani pokaže, ali aplikacija teče v Docker kontejnerju (in ID kontejnerja).

## Potek obdelave

1. **Prejem datoteke:** Flask sprejme `POST` zahtevo z `multipart/form-data` (slika + oba teksta).
2. **Obdelava:** Pillow odpre sliko, jo pravilno zasuka (EXIF), pretvori v RGB in pomanjša na največ 1000 px širine. Tekst se pretvori v velike črke, prelomi v vrstice in nariše na vrh in dno slike.
3. **Vrnitev slike:** rezultat se shrani v PNG v pomnilniku (brez zapisovanja na disk) in vrne v brskalnik kot base64 slika.

## Zagon z Dockerjem

```bash
docker build -t meme-generator .
docker run -p 5000:5000 meme-generator
```

Aplikacija je dostopna na <http://localhost:5000>.

Preverjanje, da kontejner teče:

```bash
docker ps
```

### Z Docker Compose

```bash
docker compose up --build
```

## Struktura projekta

```
.
├── app.py                 # Flask aplikacija + obdelava s Pillow
├── templates/index.html   # HTML obrazec in prikaz mema
├── static/style.css       # oblikovanje
├── requirements.txt       # Python odvisnosti
├── Dockerfile
├── docker-compose.yml
└── .github/workflows/docker-build.yml   # CI: preveri, ali se slika zgradi
```

## GitHub Actions

Ob vsakem pushu workflow `Docker build` zgradi sliko, zažene kontejner in preveri endpoint `/health`.

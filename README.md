# Image Layout Parser API

REST API zur automatischen Erkennung von Dokumenten-Layout-Regionen (Text, Titel, Tabellen, Bilder etc.) aus JPG/PNG-Buchseiten.

Basiert auf **[surya](https://github.com/VikParuchuri/surya)** (Modell `vikp/surya_layout3`) und läuft GPU-beschleunigt via Docker.

---

## Features

- `POST /detect` — Bild hochladen, JSON mit Regionen zurückbekommen
- `GET /health` — Healthcheck
- GPU-Unterstützung (NVIDIA CUDA 12.1)
- Modell-Download automatisch beim ersten Start von HuggingFace
- Persistenter Modell-Cache via Docker Volume

## Erkannte Regionen

| Label | Bedeutung |
|---|---|
| `Text` | Fließtext-Block |
| `Title` | Haupttitel |
| `Section-header` | Abschnitts-Überschrift |
| `Table` | Tabelle |
| `Picture` | Abbildung / Bild |
| `Caption` | Bildunterschrift |
| `Page-header` | Seitenkopf |
| `Page-footer` | Seitenfuß |
| `Footnote` | Fußnote |
| `Formula` | Mathematische Formel |
| `List-item` | Listeneintrag |

---

## Voraussetzungen

- Docker Desktop mit **NVIDIA Container Toolkit**
- NVIDIA GPU (getestet: RTX 4070 SUPER, 12 GB VRAM)
- NVIDIA Treiber ≥ 525

NVIDIA Container Toolkit installieren (einmalig):
```bash
# Windows: über Docker Desktop Settings → Resources → GPU
# Linux:
distribution=$(. /etc/os-release; echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list \
  | sudo tee /etc/apt/sources.list.d/nvidia-docker.list
sudo apt-get update && sudo apt-get install -y nvidia-container-toolkit
sudo systemctl restart docker
```

---

## Quickstart

```bash
# Image bauen und starten
docker compose up --build

# Beim ersten Start: ~500 MB Modell-Download von HuggingFace (einmalig)
# Danach sofort verfügbar via Volume-Cache
```

Service läuft auf **Port 5060**.

---

## API-Nutzung

### Healthcheck

```bash
curl http://localhost:5060/health
```

```json
{"status": "ok", "backend": "surya", "threshold": 0.5}
```

### Layout-Erkennung

```bash
curl -X POST \
  -F "file=@buchseite.jpg" \
  http://localhost:5060/detect
```

**Antwort:**

```json
[
  {
    "type": "Title",
    "score": 0.97,
    "bbox": {"x1": 72.0, "y1": 84.0, "x2": 523.0, "y2": 107.0},
    "page_width": 1240,
    "page_height": 1754
  },
  {
    "type": "Text",
    "score": 0.95,
    "bbox": {"x1": 72.0, "y1": 130.0, "x2": 523.0, "y2": 420.0},
    "page_width": 1240,
    "page_height": 1754
  }
]
```

### Python-Client

```python
import requests

with open("buchseite.jpg", "rb") as f:
    response = requests.post(
        "http://localhost:5060/detect",
        files={"file": ("buchseite.jpg", f, "image/jpeg")},
    )

for region in response.json():
    print(f"{region['type']:20s} score={region['score']:.2f}  bbox={region['bbox']}")
```

---

## Konfiguration

Umgebungsvariablen in `docker-compose.yml` oder per `.env`:

| Variable | Standard | Beschreibung |
|---|---|---|
| `SCORE_THRESHOLD` | `0.5` | Mindest-Konfidenz (0–1). Regionen darunter werden gefiltert. |
| `HF_HOME` | `/models` | Pfad für HuggingFace Model-Cache im Container |

Beispiel mit höherem Threshold:
```bash
SCORE_THRESHOLD=0.7 docker compose up
```

---

## Projektstruktur

```
layout-api/
├── Dockerfile            # PyTorch 2.3.1 + CUDA 12.1 Base Image
├── docker-compose.yml    # GPU-Zugriff, Port 5060, Model-Cache Volume
├── requirements.txt      # fastapi, uvicorn, surya-ocr, Pillow
└── app/
    └── main.py           # FastAPI App — POST /detect, GET /health
```

---

## CPU-Betrieb (ohne GPU)

In `docker-compose.yml` den `deploy`-Block entfernen:

```yaml
# deploy:          ← diese Zeilen löschen
#   resources:
#     reservations:
#       devices:
#         - driver: nvidia
#           count: 1
#           capabilities: [gpu]
```

Und in `Dockerfile` das Base-Image wechseln:
```dockerfile
FROM python:3.11-slim
```

Inferenz-Zeit steigt auf ~5–30 Sekunden pro Seite.

---

## Technische Details

| | |
|---|---|
| **Modell** | `vikp/surya_layout3` (HuggingFace) |
| **Framework** | surya-ocr 0.6.3 + PyTorch 2.3.1 |
| **CUDA** | 12.1 + cuDNN 8 |
| **API** | FastAPI + uvicorn |
| **Port** | 5060 |
| **Inferenz (GPU)** | ~100–300 ms pro Seite |

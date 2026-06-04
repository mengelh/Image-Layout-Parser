# Layout Parser API — Verwendung

REST API für Dokumenten-Layout-Erkennung auf Basis von **surya** (HuggingFace-Modell).

## Basis-URL

```
http://192.168.1.203:5060
```

---

## Endpunkte

### `GET /health` — Healthcheck

```bash
curl http://192.168.1.203:5060/health
```

**Antwort:**
```json
{"status": "ok", "backend": "surya", "threshold": 0.5}
```

---

### `POST /detect` — Layout-Erkennung

**Request:** `multipart/form-data`, Feld `file` (JPEG oder PNG)

**curl:**
```bash
curl -X POST \
  -F "file=@buchseite.jpg" \
  http://192.168.1.203:5060/detect
```

**Python:**
```python
import requests

with open("buchseite.jpg", "rb") as f:
    r = requests.post(
        "http://192.168.1.203:5060/detect",
        files={"file": ("buchseite.jpg", f, "image/jpeg")},
    )

for region in r.json():
    print(region["type"], region["score"], region["bbox"])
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
    "score": 0.93,
    "bbox": {"x1": 72.0, "y1": 130.0, "x2": 523.0, "y2": 420.0},
    "page_width": 1240,
    "page_height": 1754
  }
]
```

---

## Erkannte Regionen (`type`)

| Label            | Bedeutung                        |
|------------------|----------------------------------|
| `Text`           | Fließtext-Block                  |
| `Title`          | Überschrift / Titel              |
| `Table`          | Tabelle                          |
| `Figure`         | Abbildung / Bild                 |
| `Caption`        | Bildunterschrift                 |
| `Section-header` | Abschnitts-Überschrift           |
| `Page-header`    | Seitenkopf                       |
| `Page-footer`    | Seitenfuß                        |
| `Footnote`       | Fußnote                          |
| `Formula`        | Mathematische Formel             |
| `List-item`      | Listeneintrag                    |

---

## Antwort-Felder

| Feld          | Typ    | Beschreibung                        |
|---------------|--------|-------------------------------------|
| `type`        | string | Art der erkannten Region (s. oben)  |
| `score`       | float  | Konfidenz 0.0–1.0                   |
| `bbox.x1/y1`  | float  | Obere linke Ecke (Pixel)            |
| `bbox.x2/y2`  | float  | Untere rechte Ecke (Pixel)          |
| `page_width`  | int    | Bildbreite in Pixeln                |
| `page_height` | int    | Bildhöhe in Pixeln                  |

---

## Konfiguration

| Variable         | Standard | Beschreibung                          |
|------------------|----------|---------------------------------------|
| `SCORE_THRESHOLD`| `0.5`    | Mindest-Konfidenz (0–1), unter der Regionen gefiltert werden |

Beispiel mit höherem Threshold (nur sichere Treffer):
```bash
SCORE_THRESHOLD=0.7 docker compose up
```

---

## Erster Start

Beim ersten Start lädt surya automatisch ~500 MB Modellgewichte von HuggingFace.
Der Cache liegt im Docker-Volume `model_cache` und bleibt dauerhaft erhalten.

Logs beobachten:
```bash
docker compose logs -f
```

Erwartete Ausgabe beim ersten Start:
```
Downloading model from HuggingFace...
INFO: Lade surya Layout-Modell...
INFO: Modell geladen.
INFO: Application startup complete.
INFO: Uvicorn running on http://0.0.0.0:5060
```

---

## Technische Details

- **Modell:** surya layout (HuggingFace: `vikp/surya_layout`)
- **GPU:** NVIDIA RTX 4070 SUPER (12 GB VRAM)
- **Framework:** surya-ocr 0.6.3 + PyTorch 2.3.1 + CUDA 12.1
- **LAN-Adresse:** `http://192.168.1.203:5060`
- **Inferenz-Zeit:** ~100–300 ms pro Seite (GPU)

## Fehler-Codes

| Code | Bedeutung                                   |
|------|---------------------------------------------|
| 415  | Dateiformat nicht unterstützt (kein JPG/PNG)|
| 400  | Bild konnte nicht gelesen werden            |
| 500  | Interner Serverfehler                       |

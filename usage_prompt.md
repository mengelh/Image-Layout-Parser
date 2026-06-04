# Layout Parser API — Usage Prompt

You have access to a running **Layout Parser API** that detects document layout regions in images.

## Base URL

```
http://<HOST>:5060
```

Replace `<HOST>` with the IP address or hostname of the machine running the service.

---

## Endpoints

### `GET /health`

Check if the service is running.

```bash
curl http://<HOST>:5060/health
```

```json
{"status": "ok", "backend": "surya", "threshold": 0.5}
```

---

### `POST /detect`

Send a page image (JPEG or PNG), receive a list of detected layout regions.

**Request:** `multipart/form-data`, field name `file`

```bash
curl -X POST \
  -F "file=@page.jpg" \
  http://<HOST>:5060/detect
```

**Python:**
```python
import requests

with open("page.jpg", "rb") as f:
    response = requests.post(
        "http://<HOST>:5060/detect",
        files={"file": ("page.jpg", f, "image/jpeg")},
    )

regions = response.json()
for r in regions:
    print(r["type"], r["score"], r["bbox"])
```

**Response — array of region objects:**
```json
[
  {
    "type": "Title",
    "score": 0.97,
    "bbox": {"x1": 72.0, "y1": 84.0, "x2": 523.0, "y2": 107.0},
    "page_width": 1240,
    "page_height": 1754
  }
]
```

---

## Response Fields

| Field | Type | Description |
|---|---|---|
| `type` | string | Region type (see below) |
| `score` | float | Confidence 0.0–1.0 |
| `bbox.x1`, `bbox.y1` | float | Top-left corner in pixels |
| `bbox.x2`, `bbox.y2` | float | Bottom-right corner in pixels |
| `page_width` | int | Image width in pixels |
| `page_height` | int | Image height in pixels |

## Region Types

| Value | Meaning |
|---|---|
| `Text` | Body text block |
| `Title` | Main title |
| `Section-header` | Section heading |
| `Table` | Table |
| `Picture` | Figure or image |
| `Caption` | Figure caption |
| `Page-header` | Page header |
| `Page-footer` | Page footer |
| `Footnote` | Footnote |
| `Formula` | Mathematical formula |
| `List-item` | List entry |

---

## Error Codes

| Code | Meaning |
|---|---|
| `415` | Unsupported file type — only JPEG and PNG accepted |
| `400` | Image could not be read |
| `500` | Internal server error |

---

## Notes

- The API accepts one image per request. To process multiple pages, send one request per page.
- Coordinates are in pixels relative to the submitted image dimensions (`page_width` / `page_height`).
- The `score` field reflects the model's confidence. A threshold of `0.5` is applied by default; the server-side threshold can be adjusted via the `SCORE_THRESHOLD` environment variable.
- Supported input formats: JPEG, PNG. For PDF files, convert pages to images first (e.g. with `pdf2image` or `pypdfium2`).

import os
import io
import logging
from typing import List

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from PIL import Image

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

SCORE_THRESHOLD = float(os.getenv("SCORE_THRESHOLD", "0.5"))

app = FastAPI(title="Layout Parser API", version="2.0.0")

_model = None
_processor = None


def get_models():
    global _model, _processor
    if _model is None:
        logger.info("Lade surya Layout-Modell (vikp/surya_layout3) ...")
        from surya.model.detection.model import load_model, load_processor
        from surya.settings import settings
        _model = load_model(checkpoint=settings.LAYOUT_MODEL_CHECKPOINT)
        _processor = load_processor(checkpoint=settings.LAYOUT_MODEL_CHECKPOINT)
        logger.info("Modell geladen.")
    return _model, _processor


@app.on_event("startup")
async def startup_event():
    get_models()


@app.get("/health")
async def health():
    return {"status": "ok", "backend": "surya", "threshold": SCORE_THRESHOLD}


@app.post("/detect")
async def detect(file: UploadFile = File(...)) -> JSONResponse:
    if file.content_type not in ("image/jpeg", "image/png", "image/jpg"):
        raise HTTPException(
            status_code=415,
            detail=f"Nicht unterstützter Typ: {file.content_type}. Nur JPEG/PNG.",
        )

    raw = await file.read()
    try:
        image = Image.open(io.BytesIO(raw)).convert("RGB")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Bild nicht lesbar: {exc}")

    page_width, page_height = image.size
    model, processor = get_models()

    from surya.layout import batch_layout_detection
    predictions = batch_layout_detection([image], model, processor)
    layout = predictions[0]

    results: List[dict] = []
    for block in layout.bboxes:
        score = float(block.confidence) if block.confidence is not None else 1.0
        if score < SCORE_THRESHOLD:
            continue

        # polygon: [[x1,y1],[x2,y2],[x3,y3],[x4,y4]] → bbox
        xs = [p[0] for p in block.polygon]
        ys = [p[1] for p in block.polygon]
        results.append(
            {
                "type": block.label,
                "score": round(score, 4),
                "bbox": {
                    "x1": round(min(xs), 1),
                    "y1": round(min(ys), 1),
                    "x2": round(max(xs), 1),
                    "y2": round(max(ys), 1),
                },
                "page_width": page_width,
                "page_height": page_height,
            }
        )

    return JSONResponse(content=results)

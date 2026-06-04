# PyTorch 2.3.1 + CUDA 12.1 — kein detectron2-Build nötig
FROM pytorch/pytorch:2.3.1-cuda12.1-cudnn8-runtime

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
# surya lädt Modelle beim ersten Start von HuggingFace
ENV HF_HOME=/models

RUN apt-get update && apt-get install -y --no-install-recommends \
    libglib2.0-0 libsm6 libxext6 libxrender-dev libgl1-mesa-glx \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/

# Volume für HuggingFace Model-Cache
VOLUME ["/models"]

EXPOSE 5060

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "5060"]

from pathlib import Path
import threading

import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image, ImageOps
from torchvision import transforms
import sys


# LOCAL DINOV2 MODEL CONFIGURATION
if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys._MEIPASS)
else:
    BASE_DIR = Path(__file__).resolve().parent

MODEL_NAME = "dinov2_vits14"

DINOV2_REPO = (
    BASE_DIR / "models" / "dinov2" / "repository"
)

DINOV2_CHECKPOINT = (
    BASE_DIR
    / "models"
    / "dinov2"
    / "checkpoints"
    / "dinov2_vits14_pretrain.pth"
)

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

_model = None
_model_lock = threading.Lock()


def _get_model():
    """Lazily load DINOv2 on first embedding request to save RAM and startup time."""
    global _model
    if _model is not None:
        return _model

    with _model_lock:
        if _model is not None:
            return _model

        if DINOV2_REPO.exists() and DINOV2_CHECKPOINT.exists():
            if str(DINOV2_REPO) not in sys.path:
                sys.path.insert(0, str(DINOV2_REPO))

            loaded = torch.hub.load(
                str(DINOV2_REPO),
                MODEL_NAME,
                source="local",
                pretrained=False
            )

            checkpoint = torch.load(
                DINOV2_CHECKPOINT,
                map_location="cpu",
                weights_only=True
            )

            loaded.load_state_dict(checkpoint, strict=True)
        else:
            print(
                f"[DINOv2] Local model files not found at {DINOV2_CHECKPOINT}. "
                "Falling back to torch.hub (requires internet on first run)..."
            )
            try:
                loaded = torch.hub.load(
                    "facebookresearch/dinov2",
                    MODEL_NAME,
                    pretrained=True
                )
            except Exception as exc:
                raise RuntimeError(
                    f"Failed to load DINOv2 model '{MODEL_NAME}'. "
                    f"Either place the local model in '{BASE_DIR / 'models' / 'dinov2'}' "
                    "or ensure internet access for the initial torch.hub download."
                ) from exc

        loaded = loaded.to(DEVICE)
        loaded.eval()
        _model = loaded
        print(f"DINOv2 loaded successfully on: {DEVICE}")
        return _model


# DINOv2 preprocessing.
preprocess = transforms.Compose([
    transforms.Resize(
        (224, 224),
        interpolation=transforms.InterpolationMode.BICUBIC
    ),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=(0.485, 0.456, 0.406),
        std=(0.229, 0.224, 0.225)
    )
])


def extract_embedding(image_path):
    """Extract a normalized DINOv2 embedding from an image."""

    image_path = Path(image_path)

    if not image_path.is_file():
        raise FileNotFoundError(
            f"Image not found: {image_path}"
        )

    with Image.open(image_path) as image:
        image = ImageOps.exif_transpose(image)
        image = image.convert("RGB")

    image_tensor = preprocess(image).unsqueeze(0)
    image_tensor = image_tensor.to(DEVICE)

    model = _get_model()
    with torch.inference_mode():
        features = model(image_tensor)

        embedding = F.normalize(
            features,
            p=2,
            dim=1
        )

    return embedding.squeeze(0).cpu().numpy().astype(np.float32)


def cosine_similarity(embedding_a, embedding_b):
    """Calculate cosine similarity between two embeddings."""

    embedding_a = np.asarray(embedding_a, dtype=np.float32)
    embedding_b = np.asarray(embedding_b, dtype=np.float32)

    if embedding_a.shape != embedding_b.shape:
        raise ValueError("Embedding dimensions do not match.")

    norm_a = np.linalg.norm(embedding_a)
    norm_b = np.linalg.norm(embedding_b)

    if norm_a == 0 or norm_b == 0:
        raise ValueError("Cannot compare a zero embedding.")

    return float(
        np.dot(embedding_a, embedding_b) /
        (norm_a * norm_b)
    )


def save_embedding(image_path, output_path):
    """Generate and save an image embedding."""

    embedding = extract_embedding(image_path)

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    np.save(output_path, embedding)

    return embedding

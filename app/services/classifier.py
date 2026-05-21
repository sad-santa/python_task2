from functools import lru_cache
from pathlib import Path

import torch
from PIL import Image
from torchvision.models import ResNet50_Weights, resnet50

from app.config import get_settings
from app.schemas import DetectedObject

settings = get_settings()


def resolve_device() -> torch.device:
    requested = settings.classifier_device.lower()

    if requested == "auto":
        return torch.device("cuda" if torch.cuda.is_available() else "cpu")

    if requested == "cuda" and not torch.cuda.is_available():
        raise RuntimeError(
            "CLASSIFIER_DEVICE=cuda was requested, but torch.cuda.is_available() is False. "
            "Check NVIDIA driver, Docker GPU access and CUDA PyTorch installation."
        )

    if requested not in {"cuda", "cpu"}:
        raise ValueError("CLASSIFIER_DEVICE must be one of: auto, cuda, cpu")

    return torch.device(requested)


class ImageClassifier:
    def __init__(self) -> None:
        self.device = resolve_device()
        self.weights = ResNet50_Weights.DEFAULT
        self.model = resnet50(weights=self.weights)
        self.model.to(self.device)
        self.model.eval()
        self.preprocess = self.weights.transforms()
        self.categories = self.weights.meta["categories"]
        print(
            "ImageClassifier loaded: "
            f"device={self.device}, torch={torch.__version__}, cuda_build={torch.version.cuda}"
        )

    @torch.inference_mode()
    def predict(self, image_path: str | Path, top_k: int | None = None) -> list[DetectedObject]:
        k = top_k or settings.classifier_top_k
        image = Image.open(image_path).convert("RGB")
        batch = self.preprocess(image).unsqueeze(0).to(self.device)

        logits = self.model(batch)
        probabilities = torch.nn.functional.softmax(logits[0], dim=0)
        scores, indices = torch.topk(probabilities, k)

        return [
            DetectedObject(label=self.categories[idx.item()], probability=float(score.item()))
            for score, idx in zip(scores, indices, strict=True)
        ]


@lru_cache
def get_classifier() -> ImageClassifier:
    return ImageClassifier()


def classify_image(image_path: str | Path, top_k: int | None = None) -> list[DetectedObject]:
    classifier = get_classifier()
    return classifier.predict(image_path, top_k=top_k)

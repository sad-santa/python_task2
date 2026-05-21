from pathlib import Path

import pytest

from app.services.classifier import classify_image, get_classifier


@pytest.mark.model
def test_real_resnet50_loads_and_predicts(temp_image: Path):
    objects = classify_image(temp_image, top_k=3)

    assert len(objects) == 3
    for obj in objects:
        assert obj.label
        assert 0.0 <= obj.probability <= 1.0


@pytest.mark.model
def test_real_model_device_is_resolved():
    classifier = get_classifier()

    assert str(classifier.device) in {"cpu", "cuda"}

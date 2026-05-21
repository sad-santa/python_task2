from app.schemas import DetectedObject
from app.services.task_processor import deserialize_objects, serialize_objects


def test_detected_object_probability_validation():
    obj = DetectedObject(label="cat", probability=0.5)

    assert obj.label == "cat"
    assert obj.probability == 0.5


def test_objects_serialization_roundtrip():
    objects = [
        DetectedObject(label="cat", probability=0.8),
        DetectedObject(label="dog", probability=0.2),
    ]

    encoded = serialize_objects(objects)
    decoded = deserialize_objects(encoded)

    assert decoded == objects

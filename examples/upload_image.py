from pathlib import Path

import httpx

API_URL = "http://127.0.0.1:8000"
IMAGE_PATH = Path("example.jpg")


def main() -> None:
    if not IMAGE_PATH.exists():
        raise FileNotFoundError(f"Put an image at {IMAGE_PATH.resolve()} or change IMAGE_PATH")

    with IMAGE_PATH.open("rb") as f:
        response = httpx.post(
            f"{API_URL}/tasks/upload",
            files={"file": (IMAGE_PATH.name, f, "image/jpeg")},
            timeout=30,
        )

    response.raise_for_status()
    print(response.json())


if __name__ == "__main__":
    main()

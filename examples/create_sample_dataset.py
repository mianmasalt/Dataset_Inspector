from pathlib import Path

from PIL import Image


def create_sample_dataset(root: Path) -> None:
    """Create a small dataset for demonstration."""

    root.mkdir(parents=True, exist_ok=False)

    sub_dir = root / "sub"
    sub_dir.mkdir()

    image = Image.new(
        mode="RGB",
        size=(256, 256),
        color="blue"
    )

    image.save(root / "valid.jpg", format="JPEG")

    image.save(root / "valid.png", format="PNG")

    image.save(
        root / "mismatch.png",
        format="JPEG"
    )

    image.save(
        sub_dir / "nested.jpg",
        format="JPEG"
    )

    (root / "corrupted.png").write_bytes(
        b"This is not a valid image."
    )

    (root / "readme.txt").write_text(
        "Sample dataset",
        encoding="utf-8"
    )


if __name__ == "__main__":
    root = (
        Path(__file__).resolve().parents[1]
        / "test_data"
        / "demo"
    )

    create_sample_dataset(root)

    print(f"Sample dataset created at {root}")
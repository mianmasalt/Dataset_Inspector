import pytest
from PIL import Image

from dataset_tools.image_validator import ImageValidator


def test_valid_image(tmp_path):
    # Arrange
    path = tmp_path / "001.png"

    image = Image.new("RGB", (256, 128))
    image.save(path, format="PNG")

    validator = ImageValidator()

    # Act
    record = validator.validate_image(path)

    # Assert
    assert record.valid is True
    assert record.extension == ".png"
    assert record.format == "PNG"
    assert record.format_match is True
    assert record.width == 256
    assert record.height == 128
    assert record.mode == "RGB"
    assert record.size_bytes == path.stat().st_size
    assert record.error == ""


def test_format_mismatch(tmp_path):
    path = tmp_path / "001.png"

    image = Image.new("RGB", (100, 100))

    image.save(path, format="JPEG")

    validator = ImageValidator()

    record = validator.validate_image(path)

    assert record.valid is True
    assert record.extension == ".png"
    assert record.format == "JPEG"
    assert record.format_match is False
    assert record.error == ""


def test_truncated_jpeg_fails_during_decode(tmp_path):
    path = tmp_path / "truncated.jpg"
    Image.new("RGB", (100, 100)).save(path, format="JPEG")
    # Removing the end marker leaves a readable header that passes verify().
    path.write_bytes(path.read_bytes()[:-2])
    with Image.open(path) as image:
        image.verify()

    record = ImageValidator().validate_image(path)

    assert record.valid is False
    assert record.format_match is None
    assert record.size_bytes == path.stat().st_size
    assert record.error


def test_corrupted_image(tmp_path):
    path = tmp_path / "broken.png"

    path.write_bytes(b"this is not an image")

    validator = ImageValidator()

    record = validator.validate_image(path)

    assert record.valid is False
    assert record.extension == ".png"
    assert record.format is None
    assert record.format_match is None
    assert record.size_bytes == path.stat().st_size
    assert record.error


@pytest.mark.parametrize(
    "extension,format,valid,format_match",
    [
        (".jpg", "JPEG", True, True),
        (".png", "PNG", True, True),
        (".png", "JPEG", True, False),
        (".jpg", "PNG", True, False),
        (".jpe", "JPEG", True, True),
        (".txt", "JPEG", True, None),
    ],
)
def test_format(tmp_path, extension, format, valid, format_match):

    path = tmp_path / f"test{extension}"

    imag = Image.new("RGB", (256, 256))
    imag.save(path, format=format)

    validator = ImageValidator()
    record = validator.validate_image(path)

    assert record.format_match is format_match
    assert record.valid is valid


def test_no_exists_image(tmp_path):

    validator = ImageValidator()
    record = validator.validate_image(tmp_path / "1.jpg")

    assert record.valid is False
    assert record.format_match is None

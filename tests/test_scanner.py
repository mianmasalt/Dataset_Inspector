import pytest
from dataset_tools.exceptions import DatasetPathError
from dataset_tools.scanner import DatasetScanner


def test_scan_images(tmp_path):
    # Arrange
    (tmp_path / "001.jpg").touch()
    (tmp_path / "002.jpg").touch()
    (tmp_path / "003.jpg").touch()

    # Act
    scanner = DatasetScanner(root=tmp_path, extensions=[".jpg", ".png"])

    files = scanner.scan_images()

    # Assert
    assert len(files) == 3

    assert tmp_path / "001.jpg" in files
    assert tmp_path / "002.jpg" in files
    assert tmp_path / "003.jpg" in files


def test_missing_directory(tmp_path):
    missing_path = tmp_path / "missing"

    with pytest.raises(DatasetPathError):
        DatasetScanner(root=missing_path, extensions=[".jpg"])


def test_recursive_scan(sample_dataset):
    scanner = DatasetScanner(
        root=sample_dataset, extensions=[".jpg", ".png"], recursive=True
    )

    files = scanner.scan_images()

    assert len(files) == 4
    assert sample_dataset / "sub" / "004.jpg" in files


def test_non_recursive_scan(sample_dataset):
    scanner = DatasetScanner(
        root=sample_dataset, extensions=[".jpg", ".png"], recursive=False
    )

    files = scanner.scan_images()

    assert len(files) == 3
    assert sample_dataset / "sub" / "004.jpg" not in files


@pytest.mark.parametrize(
    "extensions,recursive,expected_count",
    [
        ([".jpg"], True, 2),
        ([".png"], True, 2),
        ([".jpg", ".png"], True, 4),
        ([".jpg", ".png"], False, 3),
        ([".bmp"], True, 0),
        ([".JPG", ".PNG"], True, 4),
    ],
)
def test_scan_count(sample_dataset, extensions, recursive, expected_count):
    scanner = DatasetScanner(
        root=sample_dataset, extensions=extensions, recursive=recursive
    )

    files = scanner.scan_images()

    assert len(files) == expected_count


def test_empty_directory(tmp_path):

    scanner = DatasetScanner(root=tmp_path, extensions=[".jpg"])

    files = scanner.scan_images()
    assert files == []


def test_root_is_file(tmp_path):
    # Arrange
    (tmp_path / "001.jpg").touch()
    path = tmp_path / "001.jpg"

    # Act
    with pytest.raises(DatasetPathError):
        DatasetScanner(root=path, extensions=[".jpg"])


def test_scann_twice(sample_dataset):
    scanner = DatasetScanner(
        root=sample_dataset, extensions=[".jpg", ".png"], recursive=False
    )

    expected = sorted(
        [
            sample_dataset / "001.jpg",
            sample_dataset / "002.png",
            sample_dataset / "003.PNG",
        ]
    )

    files1 = scanner.scan_images()
    files2 = scanner.scan_images()

    assert files1 == expected
    assert files2 == expected


def test_scanning_result_is_sorted(sample_dataset):
    scanner = DatasetScanner(
        root=sample_dataset, extensions=[".jpg", ".png"], recursive=False
    )

    files = scanner.scan_images()

    files_sorted = sorted(files)

    assert files == files_sorted


def test_rescan_after_file_change(tmp_path):
    first = tmp_path / "001.jpg"
    second = tmp_path / "002.jpg"

    first.touch()

    scanner = DatasetScanner(root=tmp_path, extensions=[".jpg"])

    assert scanner.scan_images() == [first]

    first.unlink()
    second.touch()

    assert scanner.scan_images() == [second]

import pytest

@pytest.fixture
def sample_dataset(tmp_path):
    """Create a temporary dataset for scanner tests.
    """

    root=tmp_path / "dataset"
    root.mkdir()

    (root / "001.jpg").touch()
    (root / "002.png").touch()
    (root / "003.PNG").touch()
    (root / "readme.txt").touch()

    sub_dir=root / "sub"
    sub_dir.mkdir()

    (sub_dir / "004.jpg").touch()

    return root


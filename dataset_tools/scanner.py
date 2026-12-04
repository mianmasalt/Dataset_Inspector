from pathlib import Path

IMAGE_SUFFIXES={".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff",".tif"}

def scan_images(root):
    """
    Scan the given root directory for image files.

    Args:
        root (str or Path): The root directory to scan.

    Returns:
        list: A list of paths to image files.
    """
    root = Path(root)
    if not root.exists():
        raise ValueError(f"Root directory does not exist: {root}")

    if not root.is_dir():
        raise ValueError(f"Root path is not a directory: {root}")
    
    image_files = []
    for file in root.rglob("*"):
        if file.is_file() and file.suffix.lower() in IMAGE_SUFFIXES:
            image_files.append(file)
    return sorted(image_files)



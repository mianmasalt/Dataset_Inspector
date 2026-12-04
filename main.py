from pathlib import Path
from dataset_tools.scanner import scan_images

def main():
    data_dir=Path("data")

    images_files=scan_images(data_dir)

    print(f"scanning directory: {data_dir}")
    print(f"found {len(images_files)} image files:")

    for image_file in images_files[:10]:
        print(image_file)

if __name__ == "__main__":
    main()
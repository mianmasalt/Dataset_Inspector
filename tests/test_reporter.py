import json
from collections import Counter
from dataset_tools.records import ImageRecord
from dataset_tools.reporter import DatasetReporter

def test_generate_summary(tmp_path):
    reporter = DatasetReporter(tmp_path)

    record_1 = ImageRecord(path = "001.jpg",format = "JPEG",width = 256,height = 256,
                           size_bytes=1000,
                           valid = True)

    record_2=ImageRecord(path = "002.png",format = "PNG",width = 512,height = 512,
                           size_bytes=2000,
                           valid = True)

    record_3=ImageRecord(path = "003.jpg",
                           size_bytes=500,
                           valid = False,
                           error="Corrupted image")

    reporter.add_record(record_1)
    reporter.add_record(record_2)
    reporter.add_record(record_3)

    summary = reporter.generate_summary()

    assert summary["total"] == 3
    assert summary["valid"] == 2
    assert summary["invalid"] == 1
    assert summary["valid_rate"] == 0.6667
    assert summary["format_counts"] == {"JPEG":1,"PNG":1}
    assert summary["resolution_counts"] == {"256x256":1,"512x512":1}


def test_empty_summary(tmp_path):
    reporter = DatasetReporter(tmp_path)

    summary = reporter.generate_summary()

    assert summary["total"] == 0
    assert summary["valid"] == 0
    assert summary["invalid"] == 0
    assert summary["valid_rate"] is None
    assert summary["format_counts"] =={}
    assert summary["resolution_counts"] == {}

def test_all_valid_summary(tmp_path):
    reporter = DatasetReporter(tmp_path)

    record_1 = ImageRecord(path = "001.jpg",format = "JPEG",width = 256,height = 256,
                           size_bytes=1000,
                           valid = True)

    record_2=ImageRecord(path = "002.png",format = "PNG",width = 512,height = 512,
                           size_bytes=2000,
                           valid = True)

    reporter.add_record(record_1)
    reporter.add_record(record_2)

    summary = reporter.generate_summary()

    assert summary["total"] == 2
    assert summary["valid"] == 2
    assert summary["invalid"] == 0
    assert summary["valid_rate"] == 1.0
    assert summary["format_counts"] == {"JPEG":1,"PNG":1}

def test_all_invalid_summary(tmp_path):
    reporter = DatasetReporter(tmp_path)

    record_1 = ImageRecord(path = "001.jpg",
                           size_bytes=1000,
                           valid = False,
                           error="Corrupted image")

    record_2=ImageRecord(path = "002.png",
                           size_bytes=2000,
                           valid = False,
                           error="Unsupported format")

    reporter.add_record(record_1)
    reporter.add_record(record_2)

    summary = reporter.generate_summary()

    assert summary["total"] == 2
    assert summary["valid"] == 0
    assert summary["invalid"] == 2
    assert summary["valid_rate"] == 0.0
    assert summary["format_counts"] == {}

def test_csv_file(tmp_path):
    reporter = DatasetReporter(tmp_path)

    record_1 = ImageRecord(path = "001.jpg",format = "JPEG",width = 256,height = 256,
                           size_bytes=1000,
                           valid = True)

    record_2=ImageRecord(path = "002.png",format = "PNG",width = 512,height = 512,
                           size_bytes=2000,
                           valid = True)

    reporter.add_record(record_1)
    reporter.add_record(record_2)

    csv_path = reporter.save_csv()

    assert csv_path.exists()

    with csv_path.open("r",encoding="utf-8-sig") as file:
        lines=file.readlines()

    assert len(lines) == 3
    assert lines[0].strip() == "path,extension,format,format_match,width,height,mode,size_bytes,valid,error"

def test_json_file(tmp_path):
    reporter = DatasetReporter(tmp_path)

    record_1 = ImageRecord(path = "001.jpg",format = "JPEG",width = 256,height = 256,
                           size_bytes=1000,
                           valid = True)

    record_2=ImageRecord(path = "002.png",format = "PNG",width = 512,height = 512,
                           size_bytes=2000,
                           valid = True)

    reporter.add_record(record_1)
    reporter.add_record(record_2)

    json_path = reporter.save_json()

    assert json_path.exists()

    with json_path.open("r",encoding="utf-8") as file:
        data=json.load(file)

    assert data["total"] == 2
    assert data["valid"] == 2
    assert data["invalid"] == 0
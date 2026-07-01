import os
from datetime import datetime

from pysorta import (
    get_available_destination,
    get_category,
    get_size_folder,
    organize_by_date,
    organize_by_size,
    organize_by_type,
)


def test_get_category_matches_known_extensions_case_insensitively():
    assert get_category(".JPG") == "Images"
    assert get_category(".pdf") == "Documents"
    assert get_category(".unknown") == "Others"
    assert get_category("") == "Others"


def test_get_available_destination_returns_original_when_name_is_free(tmp_path):
    destination = tmp_path / "photo.jpg"

    assert get_available_destination(destination) == destination


def test_get_available_destination_adds_next_number_for_collisions(tmp_path):
    (tmp_path / "photo.jpg").write_text("existing", encoding="utf-8")
    (tmp_path / "photo (1).jpg").write_text("existing", encoding="utf-8")

    assert get_available_destination(tmp_path / "photo.jpg") == (
        tmp_path / "photo (2).jpg"
    )


def test_organize_by_type_moves_files_without_overwriting_existing_names(tmp_path):
    images_folder = tmp_path / "Images"
    images_folder.mkdir()
    (images_folder / "photo.jpg").write_text("existing", encoding="utf-8")
    (images_folder / "photo (1).jpg").write_text("existing 1", encoding="utf-8")
    (tmp_path / "photo.jpg").write_text("new", encoding="utf-8")
    (tmp_path / "notes.xyz").write_text("unknown", encoding="utf-8")

    organize_by_type(tmp_path)

    assert (images_folder / "photo.jpg").read_text(encoding="utf-8") == "existing"
    assert (images_folder / "photo (1).jpg").read_text(encoding="utf-8") == "existing 1"
    assert (images_folder / "photo (2).jpg").read_text(encoding="utf-8") == "new"
    assert (tmp_path / "Others" / "notes.xyz").read_text(encoding="utf-8") == "unknown"
    assert not (tmp_path / "photo.jpg").exists()


def test_organize_by_date_uses_modified_year_and_month(tmp_path):
    item = tmp_path / "report.txt"
    item.write_text("content", encoding="utf-8")
    timestamp = datetime(2024, 6, 15, 12, 0).timestamp()

    os.utime(item, (timestamp, timestamp))

    organize_by_date(tmp_path)

    assert (tmp_path / "2024-06" / "report.txt").read_text(
        encoding="utf-8"
    ) == "content"


def test_get_size_folder_uses_expected_thresholds():
    assert get_size_folder(0).startswith("Small")
    assert get_size_folder(1024 * 1024).startswith("Medium")
    assert get_size_folder(10 * 1024 * 1024).startswith("Large")


def test_organize_by_size_moves_files_into_size_folders(tmp_path):
    small_file = tmp_path / "small.txt"
    medium_file = tmp_path / "medium.bin"
    small_file.write_text("small", encoding="utf-8")
    medium_file.write_bytes(b"x" * (1024 * 1024 + 1))

    organize_by_size(tmp_path)

    assert (tmp_path / get_size_folder(5) / "small.txt").read_text(
        encoding="utf-8"
    ) == "small"
    assert (tmp_path / get_size_folder(1024 * 1024 + 1) / "medium.bin").exists()


def test_organize_by_type_handles_empty_directory(tmp_path):
    organize_by_type(tmp_path)

    assert list(tmp_path.iterdir()) == []

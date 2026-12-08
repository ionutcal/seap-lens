from scripts.download_raw import needs_download
from src.catalog import Resource


def resource(modified):
    return Resource(2024, "contracts", "Q1", "Contracte", "https://x/c.csv", modified)


def test_missing_file_is_downloaded(tmp_path):
    assert needs_download(resource("2024-01"), tmp_path / "c.csv", {})


def test_unchanged_file_is_not_downloaded_again(tmp_path):
    path = tmp_path / "c.csv"
    path.write_text("x")
    assert not needs_download(resource("2024-01"), path, {str(path): {"modified": "2024-01"}})


def test_republished_file_is_downloaded_again(tmp_path):
    path = tmp_path / "c.csv"
    path.write_text("x")
    assert needs_download(resource("2024-06"), path, {str(path): {"modified": "2024-01"}})


def test_file_from_before_dates_were_recorded_is_kept(tmp_path):
    path = tmp_path / "c.csv"
    path.write_text("x")
    assert not needs_download(resource("2024-06"), path, {str(path): {"path": str(path)}})


def test_archived_file_comes_from_the_project_bucket(tmp_path, monkeypatch):
    import scripts.download_raw as download_raw

    archived = Resource(2022, "contracts", "Q1", "Contracte", "archive:archive/contracts/c.csv", "archived")
    copied = []
    monkeypatch.setattr(download_raw, "RAW_DIR", tmp_path)
    monkeypatch.setattr(
        download_raw, "fetch_archived", lambda r, dest: (copied.append(r.url), dest.write_text("x"))
    )
    result = download_raw.download(archived, {})
    assert copied == ["archive:archive/contracts/c.csv"]
    assert result["status"] == "ok" and result["path"].endswith("2022_Q1_c.csv")


def test_archived_file_needs_the_bucket_name(tmp_path, monkeypatch):
    import pytest

    from scripts.download_raw import fetch_archived

    monkeypatch.delenv("SEAP_BUCKET", raising=False)
    archived = Resource(2022, "contracts", "Q1", "Contracte", "archive:archive/contracts/c.csv", "archived")
    with pytest.raises(RuntimeError, match="SEAP_BUCKET"):
        fetch_archived(archived, tmp_path / "c.csv")

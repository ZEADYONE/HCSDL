import pytest

from app.datasets.snapshot import safe_asset


def test_snapshot_path_is_portable(tmp_path):
    assert safe_asset(tmp_path,'birds/sample.png')==tmp_path/'birds/sample.png'


def test_snapshot_path_cannot_escape_output(tmp_path):
    with pytest.raises(ValueError):
        safe_asset(tmp_path,'../not-in-project.png')

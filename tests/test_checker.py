"""Tests for Infra Health Monitor"""
import sys
from pathlib import Path
from unittest.mock import patch, MagicMock

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from checker import check_url, check_port, CheckResult


def test_url_check_success():
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    with patch("checker.requests.get", return_value=mock_resp):
        result = check_url({"name": "Test", "url": "https://example.com", "expected_status": 200})
    assert result.status == "up"
    assert result.error is None


def test_url_check_wrong_status():
    mock_resp = MagicMock()
    mock_resp.status_code = 404
    with patch("checker.requests.get", return_value=mock_resp):
        result = check_url({"name": "Test", "url": "https://example.com", "expected_status": 200})
    assert result.status == "down"
    assert "404" in result.error


def test_url_check_timeout():
    import requests
    with patch("checker.requests.get", side_effect=requests.Timeout):
        result = check_url({"name": "Slow", "url": "https://slow.example.com", "timeout_seconds": 1})
    assert result.status == "down"
    assert "Timeout" in result.error


def test_port_check_success():
    with patch("checker.socket.create_connection") as mock_conn:
        mock_conn.return_value = MagicMock()
        result = check_port({"name": "DB", "host": "localhost", "port": 5432})
    assert result.status == "up"


def test_port_check_failure():
    import socket
    with patch("checker.socket.create_connection", side_effect=socket.timeout):
        result = check_port({"name": "DB", "host": "unreachable", "port": 5432, "timeout_seconds": 1})
    assert result.status == "down"


def test_check_result_is_healthy():
    r = CheckResult("test", "url", "up", 100, None)
    assert r.is_healthy() is True

    r2 = CheckResult("test", "url", "down", None, "error")
    assert r2.is_healthy() is False

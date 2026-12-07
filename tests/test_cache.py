"""tests for fakeredis cache """

import time
import pytest
from api.cache import EmissionsCache

@pytest.fixture
def cache():
    """empyty cache for each test"""
    return EmissionsCache()

def test_makekey_includes_params_and_endpoints(cache):
    assert cache.make_key("/emissions/top", {"year": 2020, "n": 5}) == "/emissions/top:n=5&year=2020"

def test_make_key_ignores_param_order(cache):
    assert cache.make_key("/x", {"a": 1, "b": 2}) == cache.make_key("/x", {"b": 2, "a": 1})

def test_set_then_get_returns_response(cache):
    cache.set("/x", {"year": 2020}, [{"country": "Peru"}])
    assert cache.get("/x", {"year": 2020}) == [{"country": "Peru"}]

def test_different_params_are_cached_separately(cache):
    cache.set("/x", {"year": 2020}, "a")
    assert cache.get("/x", {"year": 2021}) is None


def test_invalidate_removes_everything(cache):
    cache.set("/x", {"year": 2020}, "a")
    cache.invalidate()
    assert cache.get("/x", {"year": 2020}) is None


def test_entry_expires_after_ttl(cache):
    cache.set("/x", None, "a", ttl=1)
    time.sleep(1.1)
    assert cache.get("/x") is None
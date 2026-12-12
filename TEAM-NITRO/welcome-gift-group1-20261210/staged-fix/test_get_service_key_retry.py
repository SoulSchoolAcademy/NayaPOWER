"""Offline proof for the staged 502 fix. No network, no real key:
urlopen and the credential surrogate are faked; the module is loaded
from the staged copy beside this file. Run: python3 test_get_service_key_retry.py"""
import importlib.util, io, json, sys, urllib.error
from unittest import mock

spec = importlib.util.spec_from_file_location(
    "sched_staged",
    "/home/hatch/workspace/team-nitro/welcome-gift-group1-20261210/staged-fix/welcome-series-scheduler-PATCHED-STAGED.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

FAKE_KEYS = json.dumps([{"name": "service_role", "api_key": "FAKE-TEST-KEY"}]).encode()

def resp_502():
    raise urllib.error.HTTPError("https://api.supabase.com", 502, "Bad Gateway", {}, io.BytesIO(b""))

class OkResp:
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def read(self): return FAKE_KEYS

sleeps = []
with mock.patch.dict(sys.modules, {"dynamic_credentials": mock.MagicMock()}):
    sys.modules["dynamic_credentials"].add_surrogate_to_request = lambda *a, **k: None
    # 1) 502, 502, then success -> key returned, 2 backoff sleeps (2s, 4s)
    calls = {"n": 0}
    def flaky(req, timeout=30):
        calls["n"] += 1
        if calls["n"] < 3: resp_502()
        return OkResp()
    with mock.patch.object(mod.urllib.request, "urlopen", flaky):
        assert mod.get_service_key(_sleep=sleeps.append) == "FAKE-TEST-KEY"
    assert calls["n"] == 3 and sleeps == [2.0, 4.0], (calls, sleeps)
    # 2) persistent 502 -> SchedulerError after 4 attempts, no raw HTTPError leak
    sleeps.clear()
    with mock.patch.object(mod.urllib.request, "urlopen", lambda req, timeout=30: resp_502()):
        try:
            mod.get_service_key(_sleep=sleeps.append); raise AssertionError("should have raised")
        except mod.SchedulerError as e:
            assert "502" in str(e) and "4 attempts" in str(e), e
    assert sleeps == [2.0, 4.0, 8.0], sleeps
    # 3) non-transient 401 -> fails at once, no retry
    calls["n"] = 0
    def unauthorized(req, timeout=30):
        calls["n"] += 1
        raise urllib.error.HTTPError("https://api.supabase.com", 401, "Unauthorized", {}, io.BytesIO(b""))
    with mock.patch.object(mod.urllib.request, "urlopen", unauthorized):
        try:
            mod.get_service_key(_sleep=lambda s: None); raise AssertionError("should have raised")
        except urllib.error.HTTPError as e:
            assert e.code == 401
    assert calls["n"] == 1
print("ALL 3 RETRY TESTS PASS: transient-502 recovered (3rd attempt) · persistent-502 -> SchedulerError after 4 attempts · 401 not retried")

"""通用模块 - Result 响应格式测试"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from snake_game.common import Result


class TestResult:
    def test_success_default(self):
        r = Result.success()
        assert r.ok is True
        assert r.code == 0
        assert r.message == "ok"
        assert r.data is None

    def test_success_with_data(self):
        r = Result.success(data=42, message="done")
        assert r.ok is True
        assert r.data == 42
        assert r.message == "done"

    def test_fail(self):
        r = Result.fail(code=1, message="err")
        assert r.ok is False
        assert r.code == 1
        assert r.message == "err"

    def test_fail_default(self):
        r = Result.fail()
        assert r.code == 1
        assert r.ok is False

    def test_ok_property(self):
        assert Result(code=0).ok is True
        assert Result(code=99).ok is False

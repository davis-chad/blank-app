"""Tests for arm_automation.step_runner."""

from __future__ import annotations

import pytest

from arm_automation.step_runner import (
    StepContext,
    StepResult,
    _STEP_REGISTRY,
    list_steps,
    register_step,
    run_step,
)


@pytest.fixture(autouse=True)
def _clean_registry():
    """Snapshot and restore the step registry around each test."""
    original = dict(_STEP_REGISTRY)
    yield
    _STEP_REGISTRY.clear()
    _STEP_REGISTRY.update(original)


class TestRegisterStep:

    def test_register_and_list(self) -> None:
        @register_step("test_step_a")
        def _step(ctx: StepContext) -> StepResult:
            return StepResult(success=True)

        assert "test_step_a" in list_steps()

    def test_duplicate_name_raises(self) -> None:
        @register_step("dup_step")
        def _step1(ctx: StepContext) -> StepResult:
            return StepResult(success=True)

        with pytest.raises(ValueError, match="already registered"):

            @register_step("dup_step")
            def _step2(ctx: StepContext) -> StepResult:
                return StepResult(success=True)


class TestRunStep:

    def test_unknown_step(self) -> None:
        result = run_step("no_such_step", StepContext())
        assert result.success is False
        assert "Unknown step" in result.message

    def test_successful_step(self) -> None:
        @register_step("good_step")
        def _step(ctx: StepContext) -> StepResult:
            return StepResult(success=True, message="ok", outputs={"x": 1})

        result = run_step("good_step", StepContext())
        assert result.success is True
        assert result.outputs == {"x": 1}

    def test_failing_step_is_caught(self) -> None:
        @register_step("bad_step")
        def _step(ctx: StepContext) -> StepResult:
            raise RuntimeError("boom")

        result = run_step("bad_step", StepContext())
        assert result.success is False
        assert "boom" in result.message

    def test_step_receives_context(self) -> None:
        captured: list[StepContext] = []

        @register_step("capture_step")
        def _step(ctx: StepContext) -> StepResult:
            captured.append(ctx)
            return StepResult(success=True)

        ctx = StepContext(sheet_id="s1", row_id="r1", params={"a": "b"})
        run_step("capture_step", ctx)

        assert len(captured) == 1
        assert captured[0].sheet_id == "s1"
        assert captured[0].params == {"a": "b"}

import pytest

from ecg_interpreter.ecg.heart_rate_analyser import analyze_heart_rate
from ecg_interpreter.models.interpretation import Diagnosis


@pytest.mark.parametrize(
    ("heart_rate", "expected"),
    [
        pytest.param(0.0, Diagnosis.BRADYCARDIA, id="at-0"),
        pytest.param(0.1, Diagnosis.BRADYCARDIA, id="above-0"),
        pytest.param(43.0, Diagnosis.BRADYCARDIA, id="low"),
        pytest.param(59.9, Diagnosis.BRADYCARDIA, id="below-60"),
        pytest.param(60.0, Diagnosis.NORMAL, id="at-60"),
        pytest.param(60.1, Diagnosis.NORMAL, id="above-60"),
        pytest.param(76.5, Diagnosis.NORMAL, id="normal"),
        pytest.param(99.9, Diagnosis.NORMAL, id="below-100"),
        pytest.param(100.0, Diagnosis.NORMAL, id="at-100"),
        pytest.param(100.1, Diagnosis.TACHYCARDIA, id="above-100"),
        pytest.param(137.0, Diagnosis.TACHYCARDIA, id="high"),
        pytest.param(299.9, Diagnosis.TACHYCARDIA, id="below-300"),
        pytest.param(300.0, Diagnosis.TACHYCARDIA, id="at-300"),
    ],
)
def test_analyze_heart_rate_classifies_valid_values(
    heart_rate: float, expected: Diagnosis
):
    result = analyze_heart_rate(heart_rate)

    assert result == expected, f"При ЧСС {heart_rate} ожидался диагноз {expected.value}"


@pytest.mark.parametrize(
    ("heart_rate", "message"),
    [
        pytest.param(-0.1, "не может быть отрицательным", id="below-0"),
        pytest.param(-28.0, "не может быть отрицательным", id="negative"),
        pytest.param(300.1, "физиологически невозможно", id="above-300"),
        pytest.param(380.0, "физиологически невозможно", id="far-above-300"),
        pytest.param(None, "Значение ЧСС не может быть пустыми", id="missing"),
        pytest.param(float("nan"), "должно быть конечным числом", id="nan"),
        pytest.param(float("inf"), "физиологически невозможно", id="positive-inf"),
        pytest.param(float("-inf"), "не может быть отрицательным", id="negative-inf"),
    ],
)
def test_analyze_heart_rate_rejects_invalid_values(heart_rate: float | None, message: str):
    with pytest.raises(ValueError, match=message):
        analyze_heart_rate(heart_rate)

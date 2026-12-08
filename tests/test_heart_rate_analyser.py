import allure
import pytest

from ecg_interpreter.ecg.heart_rate_analyser import (
    analyze_heart_rate,
    average_heart_rate,
    heart_rate_range,
)
from ecg_interpreter.models.ecg_data import ECGData
from ecg_interpreter.models.interpretation import Diagnosis


@allure.title("Классификация ЧСС ({param_id})")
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


@allure.title("Анализ отклоняет недопустимую ЧСС ({param_id})")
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


@allure.title("Средняя ЧСС по набору измерений ({param_id})")
@pytest.mark.parametrize(
    ("readings", "expected"),
    [
        pytest.param((93.4, 66.2, 78.9, 66.2), 76.175, id="fractional-rates-with-repeat"),
        pytest.param((86.4,), 86.4, id="single-reading"),
        pytest.param((60, 81), 70.5, id="two-readings"),
        pytest.param((70, 70, 70), 70, id="equal-rates"),
        pytest.param((0, 0, 0), 0, id="zero-rates"),
        pytest.param((60, 70, 80), 70, id="integer-rates"),
        pytest.param((60, 70.5, 84), 71.5, id="mixed-rates"),
        pytest.param((0, 60, 90), 50, id="zero-and-positive-rates"),
    ],
    indirect=["readings"],
)
def test_average_heart_rate_counts_each_reading(readings: list[ECGData], expected: float):
    result = average_heart_rate(readings)

    assert result == pytest.approx(expected), f"Ожидалась средняя ЧСС {expected}"


@allure.title("Для средней ЧСС нужен непустой набор ({param_id})")
@pytest.mark.parametrize(
    "dataset",
    [pytest.param([], id="empty"), pytest.param(None, id="missing")],
)
def test_average_heart_rate_requires_readings(dataset: list[ECGData] | None):
    with pytest.raises(ValueError, match="Список измерений не может быть пустым"):
        average_heart_rate(dataset)


@allure.title("Минимальная и максимальная ЧСС ({param_id})")
@pytest.mark.parametrize(
    ("readings", "expected"),
    [
        pytest.param((93.4, 66.2, 78.9, 66.2), (66.2, 93.4), id="unsorted-rates"),
        pytest.param((86.4,), (86.4, 86.4), id="single-reading"),
        pytest.param((71.8, 71.8), (71.8, 71.8), id="equal-rates"),
        pytest.param((145.0, 300.0, 0.0), (0.0, 300.0), id="outer-limits"),
        pytest.param((60, 70, 80, 90), (60, 90), id="ascending-rates"),
        pytest.param((90, 80, 70, 60), (60, 90), id="descending-rates"),
        pytest.param((70, 90, 60, 80), (60, 90), id="shuffled-rates"),
    ],
    indirect=["readings"],
)
def test_heart_rate_range_returns_min_and_max(
    readings: list[ECGData], expected: tuple[float, float]
):
    result = heart_rate_range(readings)

    assert result == expected, f"Ожидалась пара (минимум, максимум) {expected}"


@allure.title("Диапазон ЧСС без измерений вызывает исключение ({param_id})")
@pytest.mark.parametrize(
    ("dataset", "error", "message"),
    [
        pytest.param([], ValueError, "empty", id="empty"),
        pytest.param(None, TypeError, "not iterable", id="missing"),
    ],
)
def test_heart_rate_range_requires_readings(
    dataset: list[ECGData] | None, error: type[Exception], message: str
):
    with pytest.raises(error, match=message):
        heart_rate_range(dataset)

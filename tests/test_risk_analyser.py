import allure
import pytest

from ecg_interpreter.ecg.risk_analyser import risk_score
from ecg_interpreter.models.ecg_data import STSegment


@allure.title("Риск при нормальном измерении")
def test_risk_score_is_zero_for_a_normal_reading(make_reading):
    expected_risk = 0.0
    result = risk_score(make_reading())

    assert result == pytest.approx(expected_risk), f"Ожидался риск {expected_risk}"


@allure.title("Формула риска при инфаркте с нормальной ЧСС")
def test_risk_score_includes_urgent_base_at_normal_heart_rate(make_reading):
    reading = make_reading(st_segment=STSegment.ELEVATION, q_wave=True)
    # В описании функции базу и добавку за ЧСС складывают.
    expected_risk = (80.0 + 0.0) * 2.0

    result = risk_score(reading)

    assert result == pytest.approx(expected_risk), (
        f"При инфаркте с нормальной ЧСС ожидался риск {expected_risk}, получено {result}"
    )


@allure.title("Формула риска при тахикардии")
def test_risk_score_adds_heart_rate_component_for_tachycardia(make_reading):
    reading = make_reading(heart_rate=128.0)
    expected_risk = (25.0 + 5.0) * 1.2

    result = risk_score(reading)

    assert result == pytest.approx(expected_risk), (
        f"При тахикардии ожидался риск {expected_risk}, получено {result}"
    )


@allure.title("Без измерения ЭКГ расчёт риска вызывает ошибку")
def test_risk_score_requires_a_reading():
    with pytest.raises(ValueError, match="Данные ЭКГ не могут быть пустыми"):
        risk_score(None)


@allure.title("Риск проверяет ЧСС и при признаках инфаркта ({param_id})")
@pytest.mark.parametrize(
    ("heart_rate", "message"),
    [
        pytest.param(-0.1, "не может быть отрицательным", id="below-0"),
        pytest.param(300.1, "физиологически невозможно", id="above-300"),
        pytest.param(float("nan"), "должно быть конечным числом", id="nan"),
    ],
)
def test_risk_score_checks_heart_rate_before_diagnosis(
    make_reading, heart_rate: float, message: str
):
    reading = make_reading(
        heart_rate=heart_rate,
        st_segment=STSegment.ELEVATION,
        q_wave=True,
    )

    with pytest.raises(ValueError, match=message):
        risk_score(reading)

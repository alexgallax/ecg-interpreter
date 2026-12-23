import allure
import pytest

from ecg_interpreter.ecg.interpreter import interpret_ecg
from ecg_interpreter.models.ecg_data import Rhythm, STSegment
from ecg_interpreter.models.interpretation import Diagnosis, Urgency


@allure.feature("Интерпретация ЭКГ")
@allure.story("Позитивные сценарии interpret_ecg")
class TestInterpretECG:

    @allure.title("Нормальный ритм и нормальная ЧСС -> NORMAL / NONE")
    def test_interpret_normal(self, normal_reading):
        result = interpret_ecg(normal_reading)
        assert result.diagnosis == Diagnosis.NORMAL, (
            f"Ожидался диагноз NORMAL, получен {result.diagnosis}"
        )
        assert result.urgency == Urgency.NONE, (
            f"Ожидалась срочность NONE, получена {result.urgency}"
        )

    @allure.title("ST elevation + q_wave -> INFARCTION / URGENT")
    def test_interpret_infarction(self, infarction_reading):
        result = interpret_ecg(infarction_reading)
        assert result.diagnosis == Diagnosis.INFARCTION, (
            f"Ожидался диагноз INFARCTION, получен {result.diagnosis}"
        )
        assert result.urgency == Urgency.URGENT, (
            f"Ожидалась срочность URGENT, получена {result.urgency}"
        )

    @allure.title("ST elevation без q_wave -> SUSPECTED_INFARCTION / URGENT")
    def test_interpret_suspected_infarction(self, suspected_infarction_reading):
        result = interpret_ecg(suspected_infarction_reading)
        assert result.diagnosis == Diagnosis.SUSPECTED_INFARCTION, (
            f"Ожидался диагноз SUSPECTED_INFARCTION, получен {result.diagnosis}"
        )
        assert result.urgency == Urgency.URGENT, (
            f"Ожидалась срочность URGENT, получена {result.urgency}"
        )

    @allure.title("ST depression -> ISCHEMIA / PLANNED")
    def test_interpret_ischemia(self, ischemia_reading):
        result = interpret_ecg(ischemia_reading)
        assert result.diagnosis == Diagnosis.ISCHEMIA, (
            f"Ожидался диагноз ISCHEMIA, получен {result.diagnosis}"
        )
        assert result.urgency == Urgency.PLANNED, (
            f"Ожидалась срочность PLANNED, получена {result.urgency}"
        )

    @allure.title("Нерегулярный ритм -> ARRHYTHMIA / PLANNED")
    def test_interpret_arrhythmia(self, arrhythmia_reading):
        result = interpret_ecg(arrhythmia_reading)
        assert result.diagnosis == Diagnosis.ARRHYTHMIA, (
            f"Ожидался диагноз ARRHYTHMIA, получен {result.diagnosis}"
        )
        assert result.urgency == Urgency.PLANNED, (
            f"Ожидалась срочность PLANNED, получена {result.urgency}"
        )

    @allure.title("q_wave при нормальном ST и регулярном ритме -> PREVIOUS_INFARCTION / PLANNED")
    def test_interpret_previous_infarction(self, previous_infarction_reading):
        result = interpret_ecg(previous_infarction_reading)
        assert result.diagnosis == Diagnosis.PREVIOUS_INFARCTION, (
            f"Ожидался диагноз PREVIOUS_INFARCTION, получен {result.diagnosis}"
        )
        assert result.urgency == Urgency.PLANNED, (
            f"Ожидалась срочность PLANNED, получена {result.urgency}"
        )

    @allure.title("Анализ ЧСС при нормальных ST/ритме/q_wave")
    @pytest.mark.parametrize(
        ("heart_rate", "expected_diagnosis", "expected_urgency"),
        [
            pytest.param(0.0, Diagnosis.BRADYCARDIA, Urgency.PLANNED, id="min-allowed-value"),
            pytest.param(30.0, Diagnosis.BRADYCARDIA, Urgency.PLANNED, id="deep-bradycardia"),
            pytest.param(59.9, Diagnosis.BRADYCARDIA, Urgency.PLANNED, id="bradycardia-upper-boundary"),
            pytest.param(60.0, Diagnosis.NORMAL, Urgency.NONE, id="normal-lower-boundary"),
            pytest.param(100.0, Diagnosis.NORMAL, Urgency.NONE, id="normal-upper-boundary"),
            pytest.param(100.1, Diagnosis.TACHYCARDIA, Urgency.PLANNED, id="tachycardia-lower-boundary"),
            pytest.param(150.0, Diagnosis.TACHYCARDIA, Urgency.PLANNED, id="deep-tachycardia"),
            pytest.param(300.0, Diagnosis.TACHYCARDIA, Urgency.PLANNED, id="max-allowed-value"),
        ],
    )
    def test_interpret_heart_rate_boundaries(
        self, make_reading, heart_rate, expected_diagnosis, expected_urgency
    ):
        reading = make_reading(heart_rate=heart_rate)
        result = interpret_ecg(reading)
        assert result.diagnosis == expected_diagnosis, (
            f"При ЧСС {heart_rate} ожидался диагноз {expected_diagnosis}, получен {result.diagnosis}"
        )
        assert result.urgency == expected_urgency, (
            f"При ЧСС {heart_rate} ожидалась срочность {expected_urgency}, получена {result.urgency}"
        )

    @allure.title("None вместо ECGData вызывает ValueError")
    def test_interpret_none_raises(self):
        with pytest.raises(ValueError, match="Данные ЭКГ не могут быть пустыми"):
            interpret_ecg(None)
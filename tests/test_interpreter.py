import allure
import pytest

from ecg_interpreter.ecg.interpreter import interpret_ecg
from ecg_interpreter.models.ecg_data import ECGData, Rhythm, STSegment
from ecg_interpreter.models.interpretation import Diagnosis, Interpretation, Urgency


@allure.title("Диагноз и срочность по ЧСС ({param_id})")
@pytest.mark.parametrize(
    ("heart_rate", "expected"),
    [
        pytest.param(59.9, Interpretation(Diagnosis.BRADYCARDIA, Urgency.PLANNED), id="below-60"),
        pytest.param(60.0, Interpretation(Diagnosis.NORMAL, Urgency.NONE), id="at-60"),
        pytest.param(60.1, Interpretation(Diagnosis.NORMAL, Urgency.NONE), id="above-60"),
        pytest.param(76.5, Interpretation(Diagnosis.NORMAL, Urgency.NONE), id="normal"),
        pytest.param(99.9, Interpretation(Diagnosis.NORMAL, Urgency.NONE), id="below-100"),
        pytest.param(100.0, Interpretation(Diagnosis.NORMAL, Urgency.NONE), id="at-100"),
        pytest.param(100.1, Interpretation(Diagnosis.TACHYCARDIA, Urgency.PLANNED), id="above-100"),
    ],
)
def test_interpret_ecg_uses_heart_rate_without_other_signs(
    make_reading, heart_rate: float, expected: Interpretation
):
    result = interpret_ecg(make_reading(heart_rate=heart_rate))

    assert result == expected, f"При ЧСС {heart_rate} ожидалось {expected}"


@allure.title("Диагноз и срочность по признакам ЭКГ ({param_id})")
@pytest.mark.parametrize(
    ("reading", "expected"),
    [
        pytest.param(
            ECGData(74.0, Rhythm.REGULAR, STSegment.ELEVATION, q_wave=True),
            Interpretation(Diagnosis.INFARCTION, Urgency.URGENT),
            id="st-elevation-with-q",
        ),
        pytest.param(
            ECGData(74.0, Rhythm.REGULAR, STSegment.ELEVATION, q_wave=False),
            Interpretation(Diagnosis.SUSPECTED_INFARCTION, Urgency.URGENT),
            id="st-elevation-without-q",
        ),
        pytest.param(
            ECGData(74.0, Rhythm.REGULAR, STSegment.DEPRESSION, q_wave=False),
            Interpretation(Diagnosis.ISCHEMIA, Urgency.PLANNED),
            id="st-depression",
        ),
        pytest.param(
            ECGData(74.0, Rhythm.IRREGULAR, STSegment.NORMAL, q_wave=False),
            Interpretation(Diagnosis.ARRHYTHMIA, Urgency.PLANNED),
            id="irregular-rhythm",
        ),
        pytest.param(
            ECGData(74.0, Rhythm.REGULAR, STSegment.NORMAL, q_wave=True),
            Interpretation(Diagnosis.PREVIOUS_INFARCTION, Urgency.PLANNED),
            id="q-wave",
        ),
        pytest.param(
            ECGData(142.0, Rhythm.IRREGULAR, STSegment.ELEVATION, q_wave=True),
            Interpretation(Diagnosis.INFARCTION, Urgency.URGENT),
            id="infarction-before-arrhythmia",
        ),
        pytest.param(
            ECGData(84.0, Rhythm.IRREGULAR, STSegment.ELEVATION, q_wave=False),
            Interpretation(Diagnosis.SUSPECTED_INFARCTION, Urgency.URGENT),
            id="suspected-infarction-before-arrhythmia",
        ),
        pytest.param(
            ECGData(51.0, Rhythm.IRREGULAR, STSegment.DEPRESSION, q_wave=True),
            Interpretation(Diagnosis.ISCHEMIA, Urgency.PLANNED),
            id="ischemia-before-arrhythmia-and-q",
        ),
        pytest.param(
            ECGData(85.0, Rhythm.IRREGULAR, STSegment.NORMAL, q_wave=True),
            Interpretation(Diagnosis.ARRHYTHMIA, Urgency.PLANNED),
            id="arrhythmia-before-q",
        ),
        pytest.param(
            ECGData(128.0, Rhythm.REGULAR, STSegment.NORMAL, q_wave=True),
            Interpretation(Diagnosis.PREVIOUS_INFARCTION, Urgency.PLANNED),
            id="q-wave-before-tachycardia",
        ),
    ],
)
def test_interpret_ecg_applies_diagnostic_rules(
    reading: ECGData, expected: Interpretation
):
    result = interpret_ecg(reading)

    assert result == expected, f"Для {reading} ожидалось {expected}"


@allure.title("Без измерения ЭКГ интерпретация вызывает ошибку")
def test_interpret_ecg_requires_a_reading():
    with pytest.raises(ValueError, match="Данные ЭКГ не могут быть пустыми"):
        interpret_ecg(None)


@allure.title("Интерпретация отклоняет недопустимую ЧСС ({param_id})")
@pytest.mark.parametrize(
    ("heart_rate", "message"),
    [
        pytest.param(-0.1, "не может быть отрицательным", id="below-0"),
        pytest.param(-28.0, "не может быть отрицательным", id="negative"),
        pytest.param(300.1, "физиологически невозможно", id="above-300"),
        pytest.param(380.0, "физиологически невозможно", id="far-above-300"),
        pytest.param(None, "Значение ЧСС не может быть пустыми", id="missing"),
        pytest.param(float("nan"), "должно быть конечным числом", id="nan"),
    ],
)
def test_interpret_ecg_rejects_invalid_heart_rate_without_other_signs(
    make_reading, heart_rate: float | None, message: str
):
    reading = make_reading(heart_rate=heart_rate)

    with pytest.raises(ValueError, match=message):
        interpret_ecg(reading)

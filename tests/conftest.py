import pytest

from ecg_interpreter.models.ecg_data import ECGData, Rhythm, STSegment


@pytest.fixture
def make_reading():
    def create_reading(
        *,
        heart_rate: float = 76.5,
        rhythm: Rhythm = Rhythm.REGULAR,
        st_segment: STSegment = STSegment.NORMAL,
        q_wave: bool = False,
    ) -> ECGData:
        return ECGData(heart_rate, rhythm, st_segment, q_wave)

    return create_reading


@pytest.fixture
def readings(request: pytest.FixtureRequest, make_reading) -> list[ECGData]:
    return [make_reading(heart_rate=rate) for rate in request.param]

import pytest
from pydantic import ValidationError

from app.models.schemas import IoTDataIn


def test_iot_data_valid() -> None:
    data = IoTDataIn(
        user_id="U1001", metric_1=30.2, metric_2=90, metric_3=1, timestamp=1700000000
    )
    assert data.user_id == "U1001"


def test_iot_data_invalid_metric_1() -> None:
    with pytest.raises(ValidationError):
        IoTDataIn(
            user_id="U1001",
            metric_1=140.2,
            metric_2=90,
            metric_3=1,
            timestamp=1700000000,
        )

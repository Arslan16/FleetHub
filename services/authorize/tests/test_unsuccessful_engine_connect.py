import pytest

from unittest.mock import MagicMock
from utils import wait_for_engine_connect


@pytest.mark.asyncio
async def test_wait_for_engine_connect_timeout():
    engine = MagicMock()
    engine.connect = MagicMock(
        side_effect=OSError("Connection refused")
    )

    with pytest.raises(
        TimeoutError,
        match="Database did not become available",
    ):
        await wait_for_engine_connect(
            engine=engine,
            timeout=0,
        )

    with pytest.raises(OSError):
        await wait_for_engine_connect(
            engine=engine,
            timeout=5,
        )

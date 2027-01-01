import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import settings  # noqa: E402

SCRIPT = """# The night leopard
In 1925 a leopard walks through a sleeping village. Is it an animal, or an evil spirit?
Picture: Night, wide shot: one leopard walks past the closed doors of stone houses.
The hunter goes home alone at dusk. The leopard had followed him all the way.
Picture: Dusk: a man with a hat walks along a path and behind him one leopard steps out of the bushes.
In the morning there are paw prints at the gate.
Picture: Morning: a line of paw prints in the dust beside a wooden gate.
It crosses the river by the long bridge.
Picture: Night: one leopard walks across a long bridge above a river.
"""


@pytest.fixture
def cfg(tmp_path):
    return settings.load(**{"output_dir": str(tmp_path / "out"), "database": str(tmp_path / "t.sqlite")})


@pytest.fixture
def script():
    return SCRIPT


@pytest.fixture
def db(tmp_path):
    from database.db import DB
    return DB(tmp_path / "t.sqlite")


@pytest.fixture
def scene():
    """Dark ground with one bright subject right of the middle."""
    im = np.zeros((720, 1280, 3), np.uint8)
    im[:] = (30, 40, 25)
    im[200:560, 760:1060] = (60, 150, 230)
    return im

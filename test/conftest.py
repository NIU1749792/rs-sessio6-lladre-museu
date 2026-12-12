"""Fixtures de pytest per a l'API Flask."""

import pytest

from src.app import crear_app


@pytest.fixture
def app():
    aplicacio = crear_app()
    aplicacio.config.update(TESTING=True)
    return aplicacio

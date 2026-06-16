from __future__ import annotations

import pytest

from app.services.exceptions import NotFoundError


def test_delete_customer_returns_not_found_when_already_deleted(
    customer_service,
    sample_customer,
    db_session,
):
    customer_service.delete(sample_customer.id)
    db_session.commit()

    with pytest.raises(NotFoundError):
        customer_service.delete(sample_customer.id)

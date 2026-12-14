"""Update a maintenance ticket in the PostgreSQL tickets table."""

import logging
from typing import Any

import psycopg

from src.common.db import get_db_connection


def update_ticket(
    ticket_id: int,
    category: str | None = None,
    description: str | None = None,
    house_address: str | None = None,
    priority: str | None = None,
    status: str | None = None,
    reported_by: str | None = None,
    assigned_to: str | None = None,
) -> dict[str, Any] | None:
    """Update supplied ticket fields and return the updated row.

    Fields left as ``None`` are not changed. Returns ``None`` if ``ticket_id``
    does not identify an existing ticket.

    Raises:
        ValueError: If no fields are supplied or a supplied value is invalid.
        psycopg.Error: If PostgreSQL rejects the update or the connection fails.
    """
    supplied_fields = (
        ("category", category),
        ("description", description),
        ("house_address", house_address),
        ("priority", priority),
        ("status", status),
        ("reported_by", reported_by),
        ("assigned_to", assigned_to),
    )
    fields = [(name, value) for name, value in supplied_fields if value is not None]
    if not fields:
        raise ValueError("Provide at least one ticket field to update.")

    for name, value in fields:
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{name} must be a non-empty string.")
        if name == "category" and len(value) > 50:
            raise ValueError("category must be at most 50 characters.")

    assignments = ", ".join(f"{name} = %s" for name, _ in fields)
    values = [value for _, value in fields]
    values.append(ticket_id)
    query = f"UPDATE tickets SET {assignments} WHERE id = %s RETURNING *"

    logging.info("Updating maintenance ticket.")
    try:
        with get_db_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(query, values)
                ticket = cursor.fetchone()
    except psycopg.Error:
        logging.info("Ticket update failed.")
        raise

    if ticket is None:
        logging.info("No ticket matched the supplied identifier for update.")
        return None

    logging.info("Ticket updated successfully.")
    return dict(ticket)

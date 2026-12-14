import unittest
from unittest.mock import MagicMock, patch

from src.tools.update_ticket import update_ticket


class UpdateTicketTests(unittest.TestCase):
    @patch("src.tools.update_ticket.get_db_connection")
    def test_updates_only_supplied_fields_and_returns_database_row(
        self, get_connection
    ):
        updated_row = {"id": 12, "description": "Repaired leak", "status": "resolved"}
        connection = get_connection.return_value.__enter__.return_value
        cursor = MagicMock()
        connection.cursor.return_value.__enter__.return_value = cursor
        cursor.fetchone.return_value = updated_row

        result = update_ticket(
            ticket_id=12,
            description="Repaired leak",
            status="resolved",
        )

        self.assertEqual(result, updated_row)
        cursor.execute.assert_called_once_with(
            "UPDATE tickets SET description = %s, status = %s "
            "WHERE id = %s RETURNING *",
            ["Repaired leak", "resolved", 12],
        )

    @patch("src.tools.update_ticket.get_db_connection")
    def test_requires_at_least_one_field_to_update(self, get_connection):
        with self.assertRaisesRegex(ValueError, "at least one"):
            update_ticket(ticket_id=12)

        get_connection.assert_not_called()

    @patch("src.tools.update_ticket.get_db_connection")
    def test_rejects_invalid_values_without_connecting(self, get_connection):
        with self.assertRaisesRegex(ValueError, "category must be a non-empty string"):
            update_ticket(ticket_id=12, category=" ")

        get_connection.assert_not_called()

    @patch("src.tools.update_ticket.get_db_connection")
    def test_returns_none_when_ticket_does_not_exist(self, get_connection):
        connection = get_connection.return_value.__enter__.return_value
        cursor = MagicMock()
        connection.cursor.return_value.__enter__.return_value = cursor
        cursor.fetchone.return_value = None

        self.assertIsNone(update_ticket(ticket_id=999, status="closed"))


if __name__ == "__main__":
    unittest.main()

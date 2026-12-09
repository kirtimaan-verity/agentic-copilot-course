"""
Database constraint tests.

Demonstrates: the rollback fixture (db_session), PRAGMA FK enforcement,
one test per constraint, pytest.raises for IntegrityError.
"""
import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError


def test_task_requires_title_not_null(db_session):
    """Verifies inserting a task with NULL title raises IntegrityError."""
    with pytest.raises(IntegrityError):
        db_session.execute(text(
            "INSERT INTO tasks (title, priority, status) VALUES (NULL, 'low', 'active')"
        ))
        db_session.flush()


def test_task_priority_check_constraint(db_session):
    """Verifies an invalid priority value violates the CHECK constraint."""
    with pytest.raises(IntegrityError):
        db_session.execute(text(
            "INSERT INTO tasks (title, priority, status) VALUES ('T', 'urgent', 'active')"
        ))
        db_session.flush()


def test_task_title_length_check_constraint(db_session):
    """Verifies a title over 200 chars violates the CHECK constraint."""
    long_title = "A" * 201
    with pytest.raises(IntegrityError):
        db_session.execute(text(
            "INSERT INTO tasks (title, priority, status) VALUES (:t, 'low', 'active')"
        ), {"t": long_title})
        db_session.flush()


def test_user_email_unique_constraint(db_session):
    """Verifies duplicate emails violate the UNIQUE constraint."""
    db_session.execute(text(
        "INSERT INTO users (email, password_hash, display_name) "
        "VALUES ('dup@example.com', 'h', 'One')"
    ))
    db_session.flush()
    with pytest.raises(IntegrityError):
        db_session.execute(text(
            "INSERT INTO users (email, password_hash, display_name) "
            "VALUES ('dup@example.com', 'h', 'Two')"
        ))
        db_session.flush()


def test_task_foreign_key_enforced(db_session):
    """Verifies a task with a non-existent user_id violates the FK constraint.

    This test only passes because the db_session fixture sets
    PRAGMA foreign_keys = ON. Without it, SQLite would accept the row.
    """
    with pytest.raises(IntegrityError):
        db_session.execute(text(
            "INSERT INTO tasks (title, priority, status, user_id) "
            "VALUES ('Orphan', 'low', 'active', 99999)"
        ))
        db_session.flush()


def test_task_default_status_is_active(db_session):
    """Verifies a task inserted without status defaults to 'active'."""
    db_session.execute(text(
        "INSERT INTO tasks (title, priority) VALUES ('Defaults', 'low')"
    ))
    db_session.flush()
    row = db_session.execute(text(
        "SELECT status FROM tasks WHERE title = 'Defaults'"
    )).fetchone()
    assert row[0] == "active", "Default status should be 'active'"

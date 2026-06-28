import pytest
import sqlite3
import os
from registration import create_db, add_user, authenticate_user, display_users
@pytest.fixture(scope="module")
def setup_database():
    """Фикстура для настройки базы данных перед тестами и её очистки после."""
    create_db()
    yield
    try:
        os.remove('users.db')
    except PermissionError:
        pass

@pytest.fixture
def connection():
    """Фикстура для получения соединения с базой данных и его закрытия после теста."""
    conn = sqlite3.connect('users.db')
    yield conn
    conn.close()


def test_create_db(setup_database, connection):
    """Тест создания базы данных и таблицы пользователей."""
    cursor = connection.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users';")
    table_exists = cursor.fetchone()
    assert table_exists, "Таблица 'users' должна существовать в базе данных."

def test_add_new_user(setup_database, connection):
    """Тест добавления нового пользователя."""
    add_user('testuser', 'testuser@example.com', 'password123')
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM users WHERE username='testuser';")
    user = cursor.fetchone()
    assert user, "Пользователь должен быть добавлен в базу данных."

def test_add_existing_user(setup_database):
    """Тест добавления пользователя с существующим логином."""
    assert add_user('duplicate', 'dup@example.com', '123456') is True
    assert add_user('duplicate', 'dup2@example.com', '654321') is False


def test_authenticate_success(setup_database):
    """Тест успешной аутентификации пользователя."""
    add_user('authuser', 'auth@example.com', 'secret')
    assert authenticate_user('authuser', 'secret') is True


def test_authenticate_nonexistent_user(setup_database):
    """Тест аутентификации несуществующего пользователя."""
    assert authenticate_user('unknown_user', 'password') is False


def test_authenticate_wrong_password(setup_database):
    """Тест аутентификации с неправильным паролем."""
    add_user('user1', 'user1@example.com', 'correct_password')
    assert authenticate_user('user1', 'wrong_password') is False


def test_display_users(setup_database, capsys):
    """Тест отображения списка пользователей."""
    add_user('display_user', 'display@example.com', '123')

    display_users()

    captured = capsys.readouterr()
    assert 'display_user' in captured.out
    assert 'display@example.com' in captured.out

# Возможные варианты тестов:
"""
Тест добавления пользователя с существующим логином.
Тест успешной аутентификации пользователя.
Тест аутентификации несуществующего пользователя.
Тест аутентификации пользователя с неправильным паролем.
Тест отображения списка пользователей.
"""
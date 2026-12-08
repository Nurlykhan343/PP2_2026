import getpass

DB_CONFIG = {
    "host": "localhost",
    "database": "snake_game_db",
    "user": "postgres",
    "password": getpass.getpass("Enter PostgreSQL password: ")
}
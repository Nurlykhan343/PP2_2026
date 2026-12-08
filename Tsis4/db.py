
import psycopg2
from config import DB_CONFIG


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def get_or_create_player(username):
    conn = get_connection()
    try:
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO players (username)
            VALUES (%s)
            ON CONFLICT (username)
            DO UPDATE SET username = EXCLUDED.username
            RETURNING id;
        """, (username,))

        player_id = cur.fetchone()[0]
        conn.commit()

        return player_id

    finally:
        conn.close()


def save_result(username, score, level):
    conn = get_connection()
    try:
        cur = conn.cursor()

        cur.execute("""
            SELECT id FROM players
            WHERE username = %s;
        """, (username,))

        player_id = cur.fetchone()[0]

        cur.execute("""
            INSERT INTO game_sessions
            (player_id, score, level_reached)
            VALUES (%s, %s, %s);
        """, (player_id, score, level))

        conn.commit()

    finally:
        conn.close()


def get_personal_best(username):
    conn = get_connection()
    try:
        cur = conn.cursor()

        cur.execute("""
            SELECT COALESCE(MAX(gs.score), 0)
            FROM game_sessions gs
            JOIN players p ON gs.player_id = p.id
            WHERE p.username = %s;
        """, (username,))

        return cur.fetchone()[0]

    finally:
        conn.close()


def get_top_scores():
    conn = get_connection()
    try:
        cur = conn.cursor()

        cur.execute("""
            SELECT p.username, gs.score,
                   gs.level_reached, gs.played_at
            FROM game_sessions gs
            JOIN players p ON gs.player_id = p.id
            ORDER BY gs.score DESC, gs.played_at ASC
            LIMIT 10;
        """)

        return cur.fetchall()

    finally:
        conn.close()
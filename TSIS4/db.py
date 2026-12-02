import psycopg2
from config import DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD


def get_connection():
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    )


def initialize_database():
    connection = None
    cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS players (
                id SERIAL PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL
            );
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS game_sessions (
                id SERIAL PRIMARY KEY,
                player_id INTEGER NOT NULL REFERENCES players(id),
                score INTEGER NOT NULL,
                level_reached INTEGER NOT NULL,
                played_at TIMESTAMP DEFAULT NOW()
            );
        """)

        connection.commit()
        return True
    except psycopg2.Error as error:
        print("Database initialization error:", error)
        return False
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


def get_or_create_player(username):
    connection = None
    cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO players (username)
            VALUES (%s)
            ON CONFLICT (username) DO UPDATE SET username = EXCLUDED.username
            RETURNING id;
            """,
            (username,)
        )

        player_id = cursor.fetchone()[0]
        connection.commit()
        return player_id
    except psycopg2.Error as error:
        print("Player error:", error)
        if connection:
            connection.rollback()
        return None
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


def save_game_result(username, score, level_reached):
    connection = None
    cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO players (username)
            VALUES (%s)
            ON CONFLICT (username) DO NOTHING;
            """,
            (username,)
        )

        cursor.execute(
            "SELECT id FROM players WHERE username = %s;",
            (username,)
        )
        player_id = cursor.fetchone()[0]

        cursor.execute(
            """
            INSERT INTO game_sessions
                (player_id, score, level_reached)
            VALUES (%s, %s, %s);
            """,
            (player_id, int(score), int(level_reached))
        )

        connection.commit()
        return True
    except psycopg2.Error as error:
        print("Could not save game result:", error)
        if connection:
            connection.rollback()
        return False
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


def get_personal_best(username):
    connection = None
    cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT COALESCE(MAX(gs.score), 0)
            FROM game_sessions gs
            JOIN players p ON p.id = gs.player_id
            WHERE p.username = %s;
            """,
            (username,)
        )

        return int(cursor.fetchone()[0])
    except psycopg2.Error as error:
        print("Could not load personal best:", error)
        return 0
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


def get_leaderboard(limit=10):
    connection = None
    cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                p.username,
                gs.score,
                gs.level_reached,
                gs.played_at
            FROM game_sessions gs
            JOIN players p ON p.id = gs.player_id
            ORDER BY gs.score DESC,
                     gs.level_reached DESC,
                     gs.played_at ASC
            LIMIT %s;
            """,
            (limit,)
        )

        return cursor.fetchall()
    except psycopg2.Error as error:
        print("Could not load leaderboard:", error)
        return []
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

import psycopg2
from config import config


def connect():
    return psycopg2.connect(**config)


# ➕ получить или создать игрока
def get_player_id(username):
    conn = connect()
    cur = conn.cursor()

    cur.execute("SELECT id FROM players WHERE username=%s", (username,))
    result = cur.fetchone()

    if result:
        player_id = result[0]
    else:
        cur.execute(
            "INSERT INTO players(username) VALUES(%s) RETURNING id",
            (username,)
        )
        player_id = cur.fetchone()[0]
        conn.commit()

    cur.close()
    conn.close()
    return player_id


# 💾 сохранить результат
def save_score(username, score, level):
    conn = connect()
    cur = conn.cursor()

    player_id = get_player_id(username)

    cur.execute(
        """
        INSERT INTO game_sessions(player_id, score, level_reached)
        VALUES(%s, %s, %s)
        """,
        (player_id, score, level)
    )

    conn.commit()
    cur.close()
    conn.close()


# 🏆 топ 10
def get_top_scores():
    conn = connect()
    cur = conn.cursor()

    cur.execute("""
        SELECT p.username, g.score, g.level_reached, g.played_at
        FROM game_sessions g
        JOIN players p ON g.player_id = p.id
        ORDER BY g.score DESC
        LIMIT 10
    """)

    rows = cur.fetchall()

    cur.close()
    conn.close()
    return rows


# ⭐ лучший результат игрока
def get_best_score(username):
    conn = connect()
    cur = conn.cursor()

    cur.execute("""
        SELECT MAX(g.score)
        FROM game_sessions g
        JOIN players p ON g.player_id = p.id
        WHERE p.username = %s
    """, (username,))

    result = cur.fetchone()[0]

    cur.close()
    conn.close()

    return result if result else 0
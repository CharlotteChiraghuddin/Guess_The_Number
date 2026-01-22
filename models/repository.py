from __future__ import annotations
from typing import List, Optional, Any, Dict
import os
import pymysql
from mysql.connector import pooling

from models.game import Game
from models.round import Round


class Repository:
    def __init__(
        self,
        host: str = "127.0.0.1",
        port: int = 3306,
        user: str = "root",
        password: str = os.getenv("MYSQL_PASSWORD"),
        database: str = "gtn",
        use_pool: bool = True,
        pool_name: str = "game_pool",
        pool_size: int = 5,
        ensure_schema: bool = True,
    ) -> None:

        # Correct config dict
        self._db_config: Dict[str, Any] = {
            "host": host,
            "port": port,
            "user": user,
            "password": password,
            "database": database,
        }

        # Optional connection pool
        self._pool = None
        if use_pool:
            self._pool = pooling.MySQLConnectionPool(
                pool_name=pool_name,
                pool_size=pool_size,
                **self._db_config,
            )

        if ensure_schema:
            self._ensure_tables()

    # -----------------------------
    # CONNECTION HANDLING
    # -----------------------------
    def _get_conn(self):
        if self._pool:
            return self._pool.get_connection()
        return pymysql.connect(**self._db_config)

    # -----------------------------
    # SCHEMA CREATION
    # -----------------------------
    def _ensure_tables(self) -> None:
        ddl_game = """
        CREATE TABLE IF NOT EXISTS game (
            id INT AUTO_INCREMENT PRIMARY KEY,
            secret_number VARCHAR(255),
            start_time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            end_time TIMESTAMP NULL,
            status VARCHAR(255) NOT NULL,
            round_limit INT
        )
        """

        ddl_rounds = """
        CREATE TABLE IF NOT EXISTS rounds (
            id INT AUTO_INCREMENT PRIMARY KEY,
            game_id INT NOT NULL,
            guess VARCHAR(255),
            exact INT,
            partial INT,
            timestamp TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (game_id) REFERENCES game(id)
        )
        """

        conn = self._get_conn()
        try:
            with conn.cursor() as cur:
                cur.execute(ddl_game)
                cur.execute(ddl_rounds)
            conn.commit()
        finally:
            conn.close()

    # -----------------------------
    # INSERT GAME
    # -----------------------------
    def insert_game(self, secret_number: str, round_limit:int, start_time: str, end_time: str, status: str) -> Game:
        sql = """
        INSERT INTO game (secret_number, round_limit,start_time, end_time, status)
        VALUES (%s, %s, %s, %s,%s)
        """

        conn = self._get_conn()
        try:
            with conn.cursor(dictionary=True) as cur:
                cur.execute(sql, (secret_number,round_limit, start_time, end_time, status))
                conn.commit()
                new_id = cur.lastrowid
                return Game(
                    id=new_id,
                    secret_number=secret_number,
                    round_limit=round_limit,
                    start_time=start_time,
                    end_time=end_time,
                    status=status,
                )
        finally:
            conn.close()

    # -----------------------------
    # INSERT ROUND
    # -----------------------------
    def insert_round(self, game_id: int, guess: str, exact: int, partial: int, timestamp: str) -> Round:
        sql = """
        INSERT INTO rounds (game_id, guess, exact, partial, timestamp)
        VALUES (%s, %s, %s, %s, %s)
        """

        conn = self._get_conn()
        try:
            with conn.cursor(dictionary=True) as cur:
                cur.execute(sql, (game_id, guess, exact, partial, timestamp))
                conn.commit()
                return Round(
                    id=cur.lastrowid,
                    game_id=game_id,
                    guess=guess,
                    exact=exact,
                    partial=partial,
                    timestamp=timestamp,
                )
        finally:
            conn.close()

    # -----------------------------
    # LIST GAMES
    # -----------------------------
    def list_games(self) -> List[Game]:
        sql = "SELECT * FROM game ORDER BY start_time DESC"

        conn = self._get_conn()
        try:
            with conn.cursor(dictionary=True) as cur:
                cur.execute(sql)
                rows = cur.fetchall()
                return [
                    Game(
                        id=row["id"],
                        secret_number=row["secret_number"],
                        round_limit=row["round_limit"],
                        start_time=row["start_time"],
                        end_time=row["end_time"],
                        status=row["status"],
                    )
                    for row in rows
                ]
        finally:
            conn.close()

    # -----------------------------
    # LIST ROUNDS
    # -----------------------------
    def list_rounds_for_game(self, game_id: int) -> List[Round]:
        sql = "SELECT * FROM rounds WHERE game_id = %s ORDER BY timestamp ASC"

        conn = self._get_conn()
        try:
            with conn.cursor(dictionary=True) as cur:
                cur.execute(sql, (game_id,))
                rows = cur.fetchall()
                return [
                    Round(
                        id=row["id"],
                        game_id=row["game_id"],
                        guess=row["guess"],
                        exact=row["exact"],
                        partial=row["partial"],
                        timestamp=row["timestamp"],
                    )
                    for row in rows
                ]
        finally:
            conn.close()

    # -----------------------------
    # GET GAME BY ID
    # -----------------------------
    def get_by_id(self, game_id: int) -> Optional[Game]:
        sql = "SELECT * FROM game WHERE id = %s"

        conn = self._get_conn()
        try:
            with conn.cursor(dictionary=True) as cur:
                cur.execute(sql, (game_id,))
                row = cur.fetchone()
                if not row:
                    return None
                return Game(
                    id=row["id"],
                    secret_number=row["secret_number"],
                    round_limit=row["round_limit"],
                    start_time=row["start_time"],
                    end_time=row["end_time"],
                    status=row["status"],
                )
        finally:
            conn.close()

    def update_status(self, game_id: int, status: str) -> Game:
        sql = "UPDATE game SET status = %s WHERE id = %s"
        conn = self._get_conn()
        try:
            with conn.cursor() as cur:
                cur.execute(sql, (status, game_id))
                conn.commit()
        finally:
            conn.close()

        return self.get_by_id(game_id)


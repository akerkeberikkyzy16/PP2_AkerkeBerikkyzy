# TSIS 4 - Snake Game

## Requirements
- Python 3
- Pygame
- psycopg2-binary
- PostgreSQL

## Install
```bash
pip install pygame psycopg2-binary
```

## Database
Create a PostgreSQL database named `snake_game`.

Then edit `config.py` and set:
- DB_HOST
- DB_PORT
- DB_NAME
- DB_USER
- DB_PASSWORD

The game creates `players` and `game_sessions` automatically on startup.

## Run
```bash
python3 main.py
```

## Features
- PostgreSQL persistent leaderboard
- Username entry
- Personal best
- Top 10 leaderboard
- Weighted and disappearing food
- Poison food
- Speed boost
- Slow motion
- Shield
- Level 3+ obstacles
- JSON settings
- Sound effects
- Main Menu / Game Over / Leaderboard / Settings

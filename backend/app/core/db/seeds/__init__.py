from sqlalchemy.engine import Connection

from app.core.db.seeds.exercises import seed_exercises

SEEDS = (seed_exercises,)


def run_seeds(connection: Connection) -> None:
    for seed in SEEDS:
        seed(connection)

import asyncio

from sqlalchemy.ext.asyncio import create_async_engine

from app.core.config import get_settings
from app.core.db.seeds import run_seeds


async def main() -> None:
    engine = create_async_engine(get_settings().database_url)
    async with engine.begin() as connection:
        await connection.run_sync(run_seeds)
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())

import os
from contextlib import asynccontextmanager
from typing import AsyncIterator, Optional

import asyncpg

_pool: Optional[asyncpg.Pool] = None


def get_database_url() -> str:
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL is not set in the environment.")
    return database_url


async def init_db_pool() -> asyncpg.Pool:
    global _pool
    if _pool is None:
        _pool = await asyncpg.create_pool(
            dsn=get_database_url(),
            min_size=1,
            max_size=10,
            command_timeout=60,
        )
    return _pool


async def close_db_pool() -> None:
    global _pool
    if _pool is not None:
        await _pool.close()
        _pool = None


async def get_db_pool() -> asyncpg.Pool:
    if _pool is None:
        return await init_db_pool()
    return _pool


@asynccontextmanager
async def get_db_connection() -> AsyncIterator[asyncpg.Connection]:
    pool = await get_db_pool()
    async with pool.acquire() as connection:
        yield connection


async def fetch_all(query: str, *args):
    pool = await get_db_pool()
    async with pool.acquire() as connection:
        return await connection.fetch(query, *args)


async def fetch_one(query: str, *args):
    pool = await get_db_pool()
    async with pool.acquire() as connection:
        return await connection.fetchrow(query, *args)


async def fetch_value(query: str, *args):
    pool = await get_db_pool()
    async with pool.acquire() as connection:
        return await connection.fetchval(query, *args)


async def execute(query: str, *args) -> str:
    pool = await get_db_pool()
    async with pool.acquire() as connection:
        return await connection.execute(query, *args)

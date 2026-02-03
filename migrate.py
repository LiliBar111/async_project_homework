import asyncio
from db import init_orm


async def create_tables():
    await init_orm()
    print("Таблицы созданы успешно!")


if __name__ == "__main__":
    asyncio.run(create_tables())
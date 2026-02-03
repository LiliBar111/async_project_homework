import asyncio
from sqlalchemy import select
from db import DbSession, SwapiCharacter


async def check_data():
    async with DbSession() as db_session:
        result = await db_session.execute(select(SwapiCharacter))
        characters = result.scalars().all()

        print(f"Всего персонажей в базе: {len(characters)}")

        print("\nПервые 5 персонажей:")
        for char in characters[:5]:
            print(f"ID: {char.character_id}, Имя: {char.name}, Пол: {char.gender}, Вес: {char.mass}")


if __name__ == "__main__":
    asyncio.run(check_data())
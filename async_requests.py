import asyncio
import datetime
from itertools import batched

import aiohttp

from db import DbSession, SwapiCharacter, close_orm, init_orm

MAX_REQUESTS = 5


async def get_people(person_id, http_session):
    try:
        response = await http_session.get(f"https://swapi.py4e.com/api/people/{person_id}/")
        if response.status == 200:
            json_data = await response.json()
            return {
                "character_id": person_id,
                "birth_year": json_data.get("birth_year", "unknown"),
                "eye_color": json_data.get("eye_color", "unknown"),
                "gender": json_data.get("gender", "unknown"),
                "hair_color": json_data.get("hair_color", "unknown"),
                "homeworld": json_data.get("homeworld", "unknown"),
                "mass": json_data.get("mass", "unknown"),
                "name": json_data.get("name", "Unknown"),
                "skin_color": json_data.get("skin_color", "unknown")
            }
        else:
            print(f"Персонаж с ID {person_id} не найден (статус: {response.status})")
            return None
    except Exception as e:
        print(f"Ошибка при получении персонажа {person_id}: {e}")
        return None


async def insert_people(people_list):
    if not people_list:
        return

    async with DbSession() as db_session:
        # Фильтруем None значения
        valid_people = [p for p in people_list if p is not None]
        if not valid_people:
            return

        # Создаем объекты ORM
        characters = []
        for person_data in valid_people:
            character = SwapiCharacter(**person_data)
            characters.append(character)

        db_session.add_all(characters)
        await db_session.commit()
        print(f"Добавлено {len(characters)} персонажей в базу данных")


async def main():
    await init_orm()

    async with aiohttp.ClientSession() as http_session:
        # Запрашиваем 100 персонажей (1-100)
        all_results = []

        for i_batch in batched(range(1, 101), MAX_REQUESTS):
            # Создаем корутины для текущего батча
            coros = [get_people(i, http_session) for i in i_batch]
            results = await asyncio.gather(*coros)
            all_results.extend(results)

            # Вставляем данные из текущего батча
            await insert_people(results)

            # Небольшая задержка чтобы не нагружать API слишком сильно
            await asyncio.sleep(0.1)

    # Статистика
    successful = len([r for r in all_results if r is not None])
    failed = len([r for r in all_results if r is None])
    print(f"\nЗагрузка завершена!")
    print(f"Успешно: {successful}, Не найдено: {failed}")

    await close_orm()


if __name__ == "__main__":
    start = datetime.datetime.now()
    asyncio.run(main())
    end = datetime.datetime.now()
    print(f"Общее время выполнения: {end - start}")
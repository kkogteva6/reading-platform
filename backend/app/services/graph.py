from typing import List
from ..schemas import Work
from ..core.neo4j import get_driver
from ..core.settings import settings


def get_works_from_neo4j() -> List[Work]:
    # Cypher-запрос: находим все узлы типа Work (произведения)
    # и через связи HAS_CONCEPT собираем их концепты (Concept)
    query = """
    MATCH (w:Work)
    OPTIONAL MATCH (w)-[r:HAS_CONCEPT]->(c:Concept)
    RETURN
      w.id AS id,
      w.title AS title,
      w.author AS author,
      w.age AS age,
      w.cover_image AS cover_image,
      w.annotation AS annotation,
      collect({name: c.name, weight: r.weight}) AS concepts
    ORDER BY w.title
    """
    # Инициализация пустого списка для хранения итоговых объектов произведений
    works: List[Work] = []
    driver = get_driver()

    with driver.session(database=settings.neo4j_database) as session:
        # Выполнение Cypher-запроса и построчный обход полученных результатов
        for rec in session.run(query):
            # Преобразование списка концептов из collect
            # в удобный Python-словарь формата {"имя_концепта": вес_связи}
            concepts_dict = {
                item["name"]: float(item["weight"])
                for item in rec["concepts"]
                # Защита от ошибок: отсеиваем узлы, у которых пока нет концептов
                if item["name"] is not None and item["weight"] is not None
            }
            # Создание объекта Work на основе данных из графа и добавление его в итоговый список
            works.append(
                Work(
                    id=rec["id"],
                    title=rec["title"],
                    author=rec["author"],
                    age=rec["age"],
                    concepts=concepts_dict, # сформированный профиль книги
                    cover_image=rec.get("cover_image"),
                    annotation=rec.get("annotation"),
                )
            )
    # Возврат полного корпуса книг с их весами
    return works

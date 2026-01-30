"""
Скрипт для заполнения базы данных тестовыми данными
Запуск: python -m app.seed
"""
import asyncio
from datetime import datetime, timedelta
import random

from sqlalchemy.ext.asyncio import AsyncSession
from app.database import async_session_maker, engine, Base
from app.models import User, Fund, Inventory, Case, Document, UserRole, DocumentType
from app.auth import get_password_hash


async def seed_database():
    async with async_session_maker() as db:
        # Create admin user
        admin = User(
            email="admin@archive.gov",
            hashed_password=get_password_hash("admin123"),
            full_name="Администратор Системы",
            role=UserRole.ADMIN.value
        )
        db.add(admin)
        
        # Create archivist
        archivist = User(
            email="archivist@archive.gov",
            hashed_password=get_password_hash("archivist123"),
            full_name="Иванов Иван Иванович",
            role=UserRole.ARCHIVIST.value
        )
        db.add(archivist)
        
        # Create researcher
        researcher = User(
            email="researcher@mail.ru",
            hashed_password=get_password_hash("researcher123"),
            full_name="Петров Пётр Петрович",
            role=UserRole.RESEARCHER.value
        )
        db.add(researcher)
        
        await db.flush()
        
        # Create funds
        funds_data = [
            {
                "number": "Р-1",
                "name": "Совет Министров",
                "description": "Документы высшего органа исполнительной власти. Постановления, распоряжения, протоколы заседаний.",
                "start_year": 1917,
                "end_year": 1991
            },
            {
                "number": "Р-5",
                "name": "Министерство образования",
                "description": "Документы по организации и развитию системы образования. Приказы, отчёты, учебные планы.",
                "start_year": 1946,
                "end_year": 2000
            },
            {
                "number": "Р-12",
                "name": "Государственный комитет по науке и технике",
                "description": "Материалы по координации научно-исследовательской деятельности, внедрению достижений науки и техники.",
                "start_year": 1957,
                "end_year": 1991
            },
            {
                "number": "Р-23",
                "name": "Министерство культуры",
                "description": "Документы по управлению учреждениями культуры, охране памятников истории и культуры.",
                "start_year": 1953,
                "end_year": 1999
            },
            {
                "number": "Р-45",
                "name": "Главное архивное управление",
                "description": "Документы по организации архивного дела, комплектованию и использованию архивных фондов.",
                "start_year": 1938,
                "end_year": 2005
            }
        ]
        
        funds = []
        for fund_data in funds_data:
            fund = Fund(**fund_data)
            db.add(fund)
            funds.append(fund)
        
        await db.flush()
        
        # Create inventories and cases for each fund
        document_titles = {
            DocumentType.DECREE: [
                "Указ о реорганизации", "Постановление о мерах", "Распоряжение о назначении",
                "Приказ об утверждении", "Решение коллегии"
            ],
            DocumentType.LETTER: [
                "Письмо в адрес министерства", "Ответ на запрос", "Служебная записка",
                "Докладная записка", "Информационное письмо"
            ],
            DocumentType.REPORT: [
                "Годовой отчёт", "Квартальный отчёт", "Справка о деятельности",
                "Доклад о результатах", "Аналитическая записка"
            ],
            DocumentType.CONTRACT: [
                "Договор о сотрудничестве", "Соглашение о взаимодействии",
                "Контракт на выполнение работ", "Протокол о намерениях"
            ],
            DocumentType.PHOTO: [
                "Фотография заседания", "Групповой портрет делегации",
                "Фотофиксация мероприятия", "Архивная фотография"
            ],
            DocumentType.MAP: [
                "План размещения", "Схема организационной структуры",
                "Карта административного деления"
            ],
            DocumentType.OTHER: [
                "Материалы конференции", "Протокол совещания",
                "Стенограмма выступления", "Статистические данные"
            ]
        }
        
        for fund in funds:
            # Create 2-3 inventories per fund
            for inv_num in range(1, random.randint(3, 5)):
                inventory = Inventory(
                    number=str(inv_num),
                    name=f"Опись № {inv_num}. Документы постоянного хранения",
                    description=f"Документы за период {fund.start_year + inv_num * 10}-{fund.start_year + (inv_num + 1) * 10} гг.",
                    fund_id=fund.id
                )
                db.add(inventory)
                await db.flush()
                
                # Create 3-5 cases per inventory
                for case_num in range(1, random.randint(4, 7)):
                    year = fund.start_year + inv_num * 10 + case_num
                    case = Case(
                        number=str(case_num),
                        title=f"Дело № {case_num}. Документы за {year} год",
                        description=f"Переписка, отчёты и распорядительные документы за {year} год.",
                        start_date=datetime(year, 1, 1),
                        end_date=datetime(year, 12, 31),
                        pages_count=random.randint(50, 300),
                        inventory_id=inventory.id
                    )
                    db.add(case)
                    await db.flush()
                    
                    # Create 5-10 documents per case
                    for doc_num in range(1, random.randint(6, 12)):
                        doc_type = random.choice(list(DocumentType))
                        titles = document_titles.get(doc_type, document_titles[DocumentType.OTHER])
                        
                        document = Document(
                            title=random.choice(titles),
                            description=f"Документ из дела № {case_num}, лист {doc_num * 5}-{doc_num * 5 + 4}",
                            document_type=doc_type.value,
                            document_date=datetime(year, random.randint(1, 12), random.randint(1, 28)),
                            page_numbers=f"{doc_num * 5}-{doc_num * 5 + 4}",
                            location=f"Хранилище {random.randint(1, 5)}, стеллаж {random.randint(1, 20)}, полка {random.randint(1, 6)}",
                            is_digitized=random.random() > 0.6,
                            case_id=case.id
                        )
                        db.add(document)
        
        await db.commit()
        print("✅ База данных успешно заполнена тестовыми данными!")
        print("\n📧 Тестовые пользователи:")
        print("   Администратор: admin@archive.gov / admin123")
        print("   Архивист: archivist@archive.gov / archivist123")
        print("   Исследователь: researcher@mail.ru / researcher123")


if __name__ == "__main__":
    asyncio.run(seed_database())

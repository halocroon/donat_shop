from sqlalchemy import select

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models import Product, REFUNDABLE_SECTIONS, User


CATALOG = [
    ("donate", "PUBG", "Mobile: 325 UC", "Игровая валюта на ID", 399),
    ("donate", "PUBG", "Mobile: 660 UC", "Игровая валюта на ID", 799),
    ("donate", "PUBG", "PC: 1000 G-Coin", "Игровая валюта для ПК-версии", 849),
    ("donate", "Mobile Legends", "172 алмаза", "Зачисление по ID и серверу", 199),
    ("donate", "Mobile Legends", "514 алмазов", "Зачисление по ID и серверу", 579),
    ("donate", "Brawl Stars", "80 гемов", "Покупка на аккаунт", 749),
    ("donate", "Brawl Stars", "170 гемов", "Покупка на аккаунт", 1499),
    ("donate", "Apex Legends", "1000 Apex Coins", "Игровая валюта", 899),
    ("donate", "Genshin Impact", "980 кристаллов", "Пополнение по UID", 1199),
    ("games", "Cyberpunk 2077", "Ключ Steam", "Мгновенная выдача ключа", 1499),
    ("games", "Elden Ring", "Ключ Steam", "Мгновенная выдача ключа", 2799),
    ("games", "Hades", "Ключ Steam", "Мгновенная выдача ключа", 599),
    ("games", "Stardew Valley", "Ключ Steam", "Мгновенная выдача ключа", 349),
    ("accounts", "Apex Legends", "Аккаунт, 20 уровень, 3 скина", "Смена почты, полный доступ", 1500),
    ("accounts", "Brawl Stars", "Аккаунт, 30 000 кубков", "Все бойцы 7 ранга", 2500),
    ("accounts", "Mobile Legends", "Аккаунт, ранг Эпик", "40 героев, 25 скинов", 1800),
    ("accounts", "PUBG", "Набор скинов на оружие", "Передача через аккаунт", 950),
    ("subs", "Xbox Game Pass", "Подписка на 1 месяц", "Код активации", 799),
    ("subs", "PlayStation Plus", "Подписка на 3 месяца", "Код активации", 2190),
    ("subs", "Discord Nitro", "Подписка на 1 месяц", "Код активации", 590),
]

with SessionLocal() as db:
    if not db.scalar(select(User).where(User.username == "admin")):
        db.add(User(username="admin", password_hash=hash_password("admin123"), role="admin"))
    if not db.scalar(select(Product)):
        for section, game, title, desc, price in CATALOG:
            db.add(Product(section=section, game=game, title=title, description=desc,
                           price=price, is_refundable=section in REFUNDABLE_SECTIONS))
    db.commit()
print("Готово: admin / admin123, каталог загружен")
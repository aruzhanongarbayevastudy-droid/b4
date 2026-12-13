from pathlib import Path
from peewee import (
    Model,
    SqliteDatabase,
    CharField,
    IntegerField
)

db = SqliteDatabase(
    Path(__file__).parent / "books.db"
)


class Book(Model):
    title = CharField()
    author = CharField()
    year = IntegerField()
    total_pages = IntegerField()
    genre = CharField()

    class Meta:
        database = db


def init_db():
    db.connect(reuse_if_open=True)
    db.create_tables([Book])
    db.close()
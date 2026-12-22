"""`flask seed`: loads a small catalogue. Safe to run more than once."""
import click
from flask.cli import with_appcontext

from models import Characters, Planets, Starships, db

DATA = {
    Characters: [
        {"name": "Luke Skywalker", "height": 172, "weight": 77},
        {"name": "Leia Organa", "height": 150, "weight": 49},
        {"name": "Darth Vader", "height": 202, "weight": 136},
    ],
    Planets: [
        {"name": "Tatooine", "diameter": 10465, "population": 200000},
        {"name": "Alderaan", "diameter": 12500, "population": 2000000000},
        {"name": "Yavin IV", "diameter": 10200, "population": 1000},
    ],
    Starships: [
        {"name": "Millennium Falcon"},
        {"name": "X-wing"},
        {"name": "Death Star"},
    ],
}


def seed():
    added = 0
    for model, rows in DATA.items():
        existing = set(db.session.scalars(db.select(model.name)))
        for row in rows:
            if row["name"] not in existing:
                db.session.add(model(**row))
                added += 1
    db.session.commit()
    return added


@click.command("seed")
@with_appcontext
def seed_command():
    click.echo(f"{seed()} records added")

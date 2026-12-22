from __future__ import annotations

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Boolean, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.schema import ForeignKey
from werkzeug.security import check_password_hash, generate_password_hash

db = SQLAlchemy()


class User(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(
        String(120), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean(), nullable=False)

    favorites: Mapped[list['FavoritesCharacters']
                      ] = relationship(back_populates='user')
    favorites_planets: Mapped[list['FavoritesPlanets']
                              ] = relationship(back_populates='user')
    favorites_starships: Mapped[list['FavoritesStarships']
                                ] = relationship(back_populates='user')

    def set_password(self, raw_password: str) -> None:
        self.password = generate_password_hash(raw_password)

    def check_password(self, raw_password: str) -> bool:
        return check_password_hash(self.password, raw_password)

    def serialize(self):
        # The password hash is deliberately left out.
        return {'id': self.id, 'email': self.email}


class Characters(db.Model):
    __tablename__ = 'characters'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    height: Mapped[int] = mapped_column(Integer)
    weight: Mapped[int] = mapped_column(Integer)
    favorites_by: Mapped[list['FavoritesCharacters']
                         ] = relationship(back_populates='character')

    def serialize(self):
        return {
            'id': self.id,
            'name': self.name,
            'height': self.height,
            'weight': self.weight,
        }


class FavoritesCharacters(db.Model):
    __tablename__ = 'favorites_characters'
    __table_args__ = (UniqueConstraint(
        'user_id', 'character_id', name='unique_favorite_character_per_user'),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('user.id'))
    character_id: Mapped[int] = mapped_column(ForeignKey('characters.id'))

    user: Mapped['User'] = relationship(back_populates='favorites')
    character: Mapped['Characters'] = relationship(
        back_populates='favorites_by')


class Planets(db.Model):
    __tablename__ = 'planets'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    diameter: Mapped[int] = mapped_column(Integer)
    population: Mapped[int] = mapped_column(Integer)

    favorites_by: Mapped[list['FavoritesPlanets']
                         ] = relationship(back_populates='planet')

    def serialize(self):
        return {
            'id': self.id,
            'name': self.name,
            'diameter': self.diameter,
            'population': self.population,
        }


class FavoritesPlanets(db.Model):
    __tablename__ = 'favorites_planets'
    __table_args__ = (UniqueConstraint(
        'user_id', 'planet_id', name='unique_favorite_planet_per_user'),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('user.id'))
    planet_id: Mapped[int] = mapped_column(ForeignKey('planets.id'))

    user: Mapped['User'] = relationship(back_populates='favorites_planets')
    planet: Mapped['Planets'] = relationship(
        back_populates='favorites_by')


class Starships(db.Model):
    __tablename__ = 'starships'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    favorites_by: Mapped[list['FavoritesStarships']
                         ] = relationship(back_populates='starship')

    def serialize(self):
        return {
            'id': self.id,
            'name': self.name,
        }


class FavoritesStarships(db.Model):
    __tablename__ = 'favorites_starships'
    __table_args__ = (UniqueConstraint(
        'user_id', 'starship_id', name='unique_favorite_starship_per_user'),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('user.id'))
    starship_id: Mapped[int] = mapped_column(ForeignKey('starships.id'))

    user: Mapped['User'] = relationship(back_populates='favorites_starships')
    starship: Mapped['Starships'] = relationship(
        back_populates='favorites_by')

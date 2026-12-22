"""HTTP endpoints: authentication, read-only catalogue and favourites."""
import re

from flask import Blueprint, jsonify, request
from flask_jwt_extended import (
    create_access_token, get_jwt_identity, jwt_required)
from sqlalchemy.exc import IntegrityError

from models import (
    Characters, FavoritesCharacters, FavoritesPlanets, FavoritesStarships,
    Planets, Starships, User, db)
from utils import APIException

api = Blueprint("api", __name__)

EMAIL_PATTERN = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
MIN_PASSWORD_LENGTH = 8
MAX_PAGE_SIZE = 100

# One entry per resource: model, favourite model and its foreign key.
# Adding a resource here is enough to expose it in every endpoint below.
CATALOGUE = {
    "characters": (Characters, FavoritesCharacters, "character_id"),
    "planets": (Planets, FavoritesPlanets, "planet_id"),
    "starships": (Starships, FavoritesStarships, "starship_id"),
}
RESOURCE = "<any(characters, planets, starships):kind>"


def read_credentials():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        raise APIException("A JSON object is required")
    email, password = body.get("email"), body.get("password")
    if not isinstance(email, str) or not isinstance(password, str):
        raise APIException("Email and password are required")
    return email.strip().lower(), password


def get_item_or_404(kind, item_id):
    item = db.session.get(CATALOGUE[kind][0], item_id)
    if item is None:
        raise APIException("Not found", 404)
    return item


def current_user():
    user = db.session.get(User, int(get_jwt_identity()))
    if user is None or not user.is_active:
        raise APIException("User is not available", 401)
    return user


def find_favorite(user, kind, item_id):
    _, favorite_model, key = CATALOGUE[kind]
    return db.session.scalar(
        db.select(favorite_model).filter_by(
            user_id=user.id, **{key: item_id}))


@api.get("/")
def index():
    return jsonify({"name": "Star Wars API", "resources": list(CATALOGUE)})


@api.post("/auth/register")
def register():
    email, password = read_credentials()
    if len(email) > 120 or not EMAIL_PATTERN.fullmatch(email):
        raise APIException("Email is not valid")
    if len(password) < MIN_PASSWORD_LENGTH:
        raise APIException(
            f"Password must have at least {MIN_PASSWORD_LENGTH} characters")

    user = User(email=email, is_active=True)
    user.set_password(password)
    db.session.add(user)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise APIException("Email is already registered", 409) from None
    return jsonify(user.serialize()), 201


@api.post("/auth/login")
def login():
    email, password = read_credentials()
    user = db.session.scalar(db.select(User).filter_by(email=email))
    # Same answer in every case, so it does not reveal which emails exist.
    if user is None or not user.is_active or not user.check_password(password):
        raise APIException("Wrong email or password", 401)
    return jsonify({"access_token": create_access_token(str(user.id))})


@api.get(f"/{RESOURCE}")
def list_items(kind):
    model = CATALOGUE[kind][0]
    page = db.paginate(
        db.select(model).order_by(model.id),
        per_page=request.args.get("per_page", 20, type=int),
        max_per_page=MAX_PAGE_SIZE)
    return jsonify({
        "results": [item.serialize() for item in page.items],
        "page": page.page,
        "pages": page.pages,
        "total": page.total,
    })


@api.get(f"/{RESOURCE}/<int:item_id>")
def get_item(kind, item_id):
    return jsonify(get_item_or_404(kind, item_id).serialize())


@api.get("/me/favorites")
@jwt_required()
def list_favorites():
    user = current_user()
    favorites = {}
    for kind, (model, favorite_model, key) in CATALOGUE.items():
        items = db.session.scalars(
            db.select(model)
            .join(favorite_model, getattr(favorite_model, key) == model.id)
            .where(favorite_model.user_id == user.id)
            .order_by(favorite_model.id))
        favorites[kind] = [item.serialize() for item in items]
    return jsonify(favorites)


@api.post(f"/me/favorites/{RESOURCE}/<int:item_id>")
@jwt_required()
def add_favorite(kind, item_id):
    user = current_user()
    item = get_item_or_404(kind, item_id)
    _, favorite_model, key = CATALOGUE[kind]
    db.session.add(favorite_model(user_id=user.id, **{key: item.id}))
    try:
        # The database constraint decides, so two simultaneous requests
        # cannot create the same favourite twice.
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise APIException("Already in favourites", 409) from None
    return jsonify(item.serialize()), 201


@api.delete(f"/me/favorites/{RESOURCE}/<int:item_id>")
@jwt_required()
def remove_favorite(kind, item_id):
    favorite = find_favorite(current_user(), kind, item_id)
    if favorite is None:
        raise APIException("Not in favourites", 404)
    db.session.delete(favorite)
    db.session.commit()
    return "", 204

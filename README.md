# Star Wars API

REST API built with Flask. It offers a public catalogue of characters, planets and starships, and lets registered users keep a private list of favourites.

[![CI](https://github.com/SashaGIT2904/FlaskStarWars/actions/workflows/ci.yml/badge.svg)](https://github.com/SashaGIT2904/FlaskStarWars/actions/workflows/ci.yml)

**Built with:** Python 3.13, Flask, SQLAlchemy 2, Flask-Migrate, Flask-JWT-Extended and Pytest.

## Endpoints

| Method | Path | Token | Description |
| :-- | :-- | :-: | :-- |
| `POST` | `/auth/register` | | Create an account |
| `POST` | `/auth/login` | | Get an access token |
| `GET` | `/characters`, `/planets`, `/starships` | | List, with `page` and `per_page` |
| `GET` | `/characters/<id>` | | Detail. Also for planets and starships |
| `GET` | `/me/favorites` | Yes | Your favourites, grouped by type |
| `POST` | `/me/favorites/<type>/<id>` | Yes | Save a favourite |
| `DELETE` | `/me/favorites/<type>/<id>` | Yes | Remove a favourite |

Errors are always JSON: `{"message": "Not found"}`.

## Run it locally

You need Python 3.13 and [Pipenv](https://pipenv.pypa.io).

```bash
git clone https://github.com/SashaGIT2904/FlaskStarWars.git
cd FlaskStarWars
pipenv install --dev
cp .env.example .env      # then fill in JWT_SECRET_KEY
pipenv run upgrade        # create the tables
pipenv run seed           # load sample data
pipenv run start          # http://localhost:3000
```

It uses SQLite unless you set `DATABASE_URL`. CI runs the migrations on PostgreSQL.

## Example

```bash
curl -X POST localhost:3000/auth/register -H "Content-Type: application/json" \
  -d '{"email": "leia@example.com", "password": "alderaan-1977"}'

curl -X POST localhost:3000/auth/login -H "Content-Type: application/json" \
  -d '{"email": "leia@example.com", "password": "alderaan-1977"}'
# {"access_token": "eyJ..."}

curl -X POST localhost:3000/me/favorites/planets/1 -H "Authorization: Bearer eyJ..."
# {"diameter": 10465, "id": 1, "name": "Tatooine", "population": 200000}
```

## Structure

```text
src/
  app.py       application factory, configuration and error handling
  api.py       endpoints
  models.py    tables and relationships
  seed.py      sample data
migrations/    database history
tests/         API tests
```

## Design decisions

- **Three favourites tables instead of one generic table.** Each one has a real foreign key, so the database guarantees that a favourite points to something that exists.
- **Duplicates are stopped by a unique constraint.** Checking first and inserting later would fail if two requests arrived together.
- **One handler per action, not per resource.** The three resources behave the same, so a small dictionary connects each URL to its models.
- **Login gives the same answer for a wrong password and an unknown email.** It does not reveal who has an account.
- **The admin panel is off by default.** Flask-Admin has no login of its own.

## Tests

```bash
pipenv run test
```

They cover authentication, pagination, invalid input, duplicates and the separation between users.

## Known limits

Login attempts are not rate limited and tokens cannot be revoked before they expire. Both would be needed before using it in production.

---

Started from the [4Geeks Academy Flask template](https://github.com/4GeeksAcademy/flask-rest-hello), which provides the initial configuration and deployment files.

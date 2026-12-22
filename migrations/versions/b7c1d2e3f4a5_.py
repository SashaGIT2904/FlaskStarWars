"""Unique favourites per user and room for modern password hashes

Revision ID: b7c1d2e3f4a5
Revises: f155b2b4130f
"""
from alembic import op
import sqlalchemy as sa

revision = 'b7c1d2e3f4a5'
down_revision = 'f155b2b4130f'
branch_labels = None
depends_on = None

FAVORITES = (('characters', 'character'), ('planets', 'planet'),
             ('starships', 'starship'))


def upgrade():
    with op.batch_alter_table('user') as batch_op:
        batch_op.alter_column('password', existing_type=sa.String(80),
                              type_=sa.String(255), existing_nullable=False)
    for table, item in FAVORITES:
        # Keep the oldest copy of any duplicate before adding the constraint.
        op.execute(
            f'DELETE FROM favorites_{table} WHERE id NOT IN (SELECT keep FROM '
            f'(SELECT MIN(id) AS keep FROM favorites_{table} '
            f'GROUP BY user_id, {item}_id) AS oldest)')
        with op.batch_alter_table(f'favorites_{table}') as batch_op:
            batch_op.create_unique_constraint(
                f'unique_favorite_{item}_per_user', ['user_id', f'{item}_id'])


def downgrade():
    for table, item in reversed(FAVORITES):
        with op.batch_alter_table(f'favorites_{table}') as batch_op:
            batch_op.drop_constraint(
                f'unique_favorite_{item}_per_user', type_='unique')
    with op.batch_alter_table('user') as batch_op:
        batch_op.alter_column('password', existing_type=sa.String(255),
                              type_=sa.String(80), existing_nullable=False)

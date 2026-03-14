from tortoise import Tortoise
from tortoise.contrib.fastapi import register_tortoise

# Initialize Tortoise ORM with SQLite
def init_db(app):
    register_tortoise(
        app,
        db_url="sqlite://db.sqlite3",  # SQLite database connection URL
        modules={"models": ["app.models"]},  # Import path to models
        generate_schemas=True,  # Automatically create tables
        add_exception_handlers=True,
    )
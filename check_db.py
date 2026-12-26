
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

database_url = os.getenv("DATABASE_URL")

if not database_url:
    print("ERROR: DATABASE_URL not found in .env")
else:
    try:
        engine = create_engine(database_url)

        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        print("SUCCESS: PostgreSQL connected!")
        print("Database connection is working.")

    except Exception as e:
        print("DATABASE CONNECTION FAILED:")
        print(repr(e))

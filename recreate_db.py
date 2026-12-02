from database.connection import engine, Base
from sqlalchemy import text

with engine.connect() as conn:
    conn.execute(text('DROP TABLE persona_studies CASCADE'))
    conn.commit()

Base.metadata.create_all(engine)

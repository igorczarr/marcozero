import os
import sys
from sqlalchemy import text

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))
from database.connection import engine

def alter_db():
    print("Executando ALTER TABLE em client_briefings...")
    with engine.connect() as conn:
        try:
            conn.execute(text("ALTER TABLE client_briefings ADD COLUMN funnel_metrics JSON DEFAULT '{}'::json;"))
            print("funnel_metrics added")
        except Exception as e:
            print(f"Skipped funnel_metrics: {e}")
            
        try:
            conn.execute(text("ALTER TABLE client_briefings ADD COLUMN scaling_bottlenecks TEXT;"))
            print("scaling_bottlenecks added")
        except Exception as e:
            print(f"Skipped scaling_bottlenecks: {e}")
            
        try:
            conn.execute(text("ALTER TABLE client_briefings ADD COLUMN competitor_moats TEXT;"))
            print("competitor_moats added")
        except Exception as e:
            print(f"Skipped competitor_moats: {e}")
            
        conn.commit()
    print("Done")

if __name__ == '__main__':
    alter_db()

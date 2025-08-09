from app import app, db
from sqlalchemy import text

# Set up Flask app context to access the DB
with app.app_context():
    try:
        # Get a DB connection
        with db.engine.connect() as conn:
            # Execute raw SQL to add the rating column
            conn.execute(text('ALTER TABLE visitor_log ADD COLUMN rating FLOAT DEFAULT 2.5'))
            conn.commit()
        print("✅ Column 'rating' added successfully to visitor_log table.")
    except Exception as e:
        print("❌ Error:", e)

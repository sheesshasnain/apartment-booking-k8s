
from app.database import Base, engine
from app import models


def initialize_database():
    Base.metadata.create_all(bind=engine)
    print("App database initialized successfully")


if __name__ == "__main__":
    initialize_database()

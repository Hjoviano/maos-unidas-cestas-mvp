from flask import Flask
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()
SessionLocal = sessionmaker(autoflush=False, autocommit=False)


def create_app(test_config=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "dev-secret-maos-unidas-2026"
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///maos_unidas.db"

    if test_config:
        app.config.update(test_config)

    engine = create_engine(
        app.config["SQLALCHEMY_DATABASE_URI"],
        connect_args={"check_same_thread": False}
        if app.config["SQLALCHEMY_DATABASE_URI"].startswith("sqlite")
        else {},
    )
    SessionLocal.configure(bind=engine)

    from app import models, routes  # noqa: F401

    Base.metadata.create_all(bind=engine)
    app.register_blueprint(routes.bp)

    return app
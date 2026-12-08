from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base


BASE_DIR = Path(__file__).resolve().parent

DATABASE_URL = f"sqlite:///{(BASE_DIR / 'inventory.db').as_posix()}"

engine = create_engine(
    DATABASE_URL,
    connect_args={
        "check_same_thread": False,
        "timeout": 10
    }
)


@event.listens_for(engine, "connect")
def configurar_sqlite(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()

    try:
        cursor.execute("PRAGMA foreign_keys = ON")
        cursor.execute("PRAGMA busy_timeout = 10000")
    finally:
        cursor.close()


SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


def inicializar_base_datos():
    from . import models

    with engine.connect() as conexion:
        try:
            conexion.exec_driver_sql("BEGIN IMMEDIATE")

            tabla_productos = conexion.exec_driver_sql(
                "SELECT name FROM sqlite_master "
                "WHERE type = 'table' AND name = 'productos'"
            ).scalar()

            if tabla_productos is not None:
                columnas = {
                    fila[1]
                    for fila in conexion.exec_driver_sql(
                        "PRAGMA table_info(productos)"
                    )
                }

                if "stock_total" not in columnas:
                    conexion.exec_driver_sql(
                        "ALTER TABLE productos "
                        "ADD COLUMN stock_total INTEGER "
                        "NOT NULL DEFAULT 0 "
                        "CHECK (stock_total >= 0)"
                    )

                if "stock_reservado" not in columnas:
                    conexion.exec_driver_sql(
                        "ALTER TABLE productos "
                        "ADD COLUMN stock_reservado INTEGER "
                        "NOT NULL DEFAULT 0 "
                        "CHECK (stock_reservado >= 0 "
                        "AND stock_reservado <= stock_total)"
                    )

            Base.metadata.create_all(bind=conexion)

            inconsistencias = conexion.exec_driver_sql(
                "SELECT COUNT(*) FROM productos "
                "WHERE stock_total < 0 "
                "OR stock_reservado < 0 "
                "OR stock_reservado > stock_total"
            ).scalar_one()

            if inconsistencias != 0:
                raise RuntimeError(
                    "Se detectaron cantidades de stock inconsistentes"
                )

            errores_fk = conexion.exec_driver_sql(
                "PRAGMA foreign_key_check"
            ).fetchall()

            if errores_fk:
                raise RuntimeError(
                    "Se detectaron errores de integridad referencial"
                )

            conexion.commit()

        except Exception:
            conexion.rollback()
            raise

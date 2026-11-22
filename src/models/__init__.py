from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from quart_bcrypt import Bcrypt
from src.config import config
bcrypt = Bcrypt()
# postgresql+psycopg:// is served by psycopg 3, which supports both sync and async. Alembic keeps using its own sync engine (see migrations/env.py).
# used only by UserModel, through SQLAlchemy async on the main event loop.
# pool_size=2, max_overflow=3	max connections: 5
# At startup: create_async_engine(...) opens nothing. The pool is created empty.
# First use: the first time code runs async with SessionLocal() and a query (for example, the first login), the pool opens a connection.
# After use: when the session closes, the connection is returned to the pool and stays open for reuse, up to pool_size. It is only closed at engine.dispose(), by pool_recycle if you set it, or when pool_pre_ping finds it dead.
engine = create_async_engine(config.SQLALCHEMY_DATABASE_URI, pool_pre_ping=True, pool_size=1, max_overflow=2)
# expire_on_commit=False: after commit() the instances keep their loaded attribute values. Otherwise accessing
# an attribute would trigger an implicit lazy refresh (blocking IO) which is not allowed with AsyncSession.
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

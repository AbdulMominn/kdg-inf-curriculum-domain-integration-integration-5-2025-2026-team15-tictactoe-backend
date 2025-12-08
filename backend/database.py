import os
from datetime import datetime, timezone

from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    DateTime,
    Float,
    ForeignKey,
    BigInteger
)

from sqlalchemy.orm import sessionmaker, declarative_base, relationship
from sqlalchemy.dialects.postgresql import JSONB

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL not set, check compose file to check configuration")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class GameDB(Base):
    """maps to games table ; game_id UUID PRIMARY KEY"""
    __tablename__ = "games"

    # uuid's in python are string
    game_id = Column(String, primary_key=True)
    player_x_type = Column(String, nullable=False)
    player_o_type = Column(String, nullable=False)
    player_x_skill = Column(String, nullable= True)
    player_o_skill = Column(String, nullable=True)
    started_at = Column(DateTime, nullable=False, default=datetime.now(timezone.utc))
    finished_at = Column(DateTime, nullable=True)
    result = Column(Integer, nullable=True)
    total_moves = Column(Integer, nullable=True)

    moves = relationship("MoveDB", back_populates="game")

class MoveDB(Base):
    """maps to moves table """
    __tablename__ = "moves"

    move_id = Column(BigInteger, primary_key=True, autoincrement=True)
    game_id = Column(String, ForeignKey("games.game_id"), nullable=False)
    move_number = Column(Integer, nullable=False)
    player_mark = Column(String, nullable=False)
    player_type = Column(String, nullable=False)
    ai_skill = Column(String, nullable=True)
    row = Column(Integer, nullable=False)
    col = Column(Integer, nullable=False)
    state_before = Column(JSONB, nullable=False)
    state_after = Column(JSONB, nullable=False)
    legal_actions = Column(JSONB, nullable=True)
    evaluation_value = Column(Float, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    game = relationship("GameDB", back_populates="moves")

class GamePlayerDB(Base):
    """maps to game_players table. we'll probably only use this once the game is integrated in the platform"""
    __tablename__ = "game_players"

    game_id = Column(String, ForeignKey("games.game_id"), primary_key=True)
    player_id = Column(String, primary_key=True)
    mark = Column(String, nullable=False)
    role = Column(String, nullable=False)

def get_session():
    """helper to get a db session, use "with get_session() as s" or manually open/close """
    return SessionLocal()
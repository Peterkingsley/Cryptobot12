from sqlalchemy import Column, BigInteger, String, Numeric, Boolean, DateTime, Text, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    id = Column(BigInteger, primary_key=True)
    platform_id = Column(String(64), unique=True, nullable=False)
    username = Column(String(128))
    language = Column(String(8), default='en')
    chart_theme = Column(String(32), default='dark')
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Group(Base):
    __tablename__ = 'groups'
    id = Column(BigInteger, primary_key=True)
    tg_group_id = Column(String(64), unique=True, nullable=False)
    name = Column(String(256))
    dapp_token = Column(String(128), unique=True)
    settings = Column(JSON, default={})
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Signal(Base):
    __tablename__ = 'signals'
    id = Column(BigInteger, primary_key=True)
    group_id = Column(BigInteger, ForeignKey('groups.id'))
    user_id = Column(BigInteger, ForeignKey('users.id'))
    pair = Column(String(32), nullable=False)
    direction = Column(String(8), nullable=False) # LONG | SHORT
    entry_low = Column(Numeric(20, 8), nullable=False)
    entry_high = Column(Numeric(20, 8))
    stop_loss = Column(Numeric(20, 8), nullable=False)
    tp1 = Column(Numeric(20, 8), nullable=False)
    tp2 = Column(Numeric(20, 8))
    tp3 = Column(Numeric(20, 8))
    tp1_hit = Column(Boolean, default=False)
    tp2_hit = Column(Boolean, default=False)
    tp3_hit = Column(Boolean, default=False)
    leverage = Column(BigInteger) # SmallInt in spec but BigInteger is safer for SQLAlchemy Column type mapping if not specified
    note = Column(Text)
    status = Column(String(16), default='PENDING')
    entry_price_hit = Column(Numeric(20, 8))
    entry_time = Column(DateTime(timezone=True))
    exit_price = Column(Numeric(20, 8))
    exit_time = Column(DateTime(timezone=True))
    pnl_pct = Column(Numeric(10, 4))
    tg_message_id = Column(BigInteger)
    posted_at = Column(DateTime(timezone=True), server_default=func.now())

class Alert(Base):
    __tablename__ = 'alerts'
    id = Column(BigInteger, primary_key=True)
    group_id = Column(BigInteger, ForeignKey('groups.id'))
    user_id = Column(BigInteger, ForeignKey('users.id'))
    type = Column(String(32), nullable=False)
    pair = Column(String(32))
    params = Column(JSON, nullable=False, default={})
    fires_once = Column(Boolean, default=True)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

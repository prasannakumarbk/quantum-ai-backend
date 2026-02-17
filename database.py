from sqlalchemy import create_engine, Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import sessionmaker, relationship, declarative_base

DATABASE_URL = "sqlite:///./quantum_saas.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()


# -----------------------------
# User Table
# -----------------------------
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True)
    password = Column(String)
    generation_count = Column(Integer, default=0)

    experiments = relationship("Experiment", back_populates="owner")



# -----------------------------
# Experiment Table
# -----------------------------
class Experiment(Base):
    __tablename__ = "experiments"

    id = Column(Integer, primary_key=True, index=True)
    user_prompt = Column(Text)
    circuit_type = Column(String)
    qubits = Column(Integer)
    measurement_results = Column(Text)

    user_id = Column(Integer, ForeignKey("users.id"))
    owner = relationship("User", back_populates="experiments")


Base.metadata.create_all(bind=engine)

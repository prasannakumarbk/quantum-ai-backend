from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import func
import json

from database import SessionLocal, User, Experiment
from auth import hash_password, verify_password, create_access_token
from ai_parser import generate_circuit_from_ai, generate_research_report
from quantum_engine import build_dynamic_circuit, execute_circuit

app = FastAPI()

# ----------------------------------
# CONFIGURATION
# ----------------------------------
MAX_FREE_RUNS = 1000   # Increased for internship testing

# ----------------------------------
# Enable CORS
# ----------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------------------------
# Database Dependency
# ----------------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ----------------------------------
# Schemas
# ----------------------------------
class UserCreate(BaseModel):
    username: str
    password: str

class PromptRequest(BaseModel):
    username: str
    prompt: str
    mode: str = "ideal"

# ----------------------------------
# ROOT
# ----------------------------------
@app.get("/")
def home():
    return {"message": "Quantum AI SaaS Running 🚀"}

# ----------------------------------
# REGISTER
# ----------------------------------
@app.post("/register")
def register(user: UserCreate, db: Session = Depends(get_db)):

    existing = db.query(User).filter(User.username == user.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="User already exists")

    new_user = User(
        username=user.username,
        password=hash_password(user.password),
        generation_count=0
    )

    db.add(new_user)
    db.commit()

    return {"message": "User registered successfully"}

# ----------------------------------
# LOGIN
# ----------------------------------
@app.post("/login")
def login(user: UserCreate, db: Session = Depends(get_db)):

    db_user = db.query(User).filter(User.username == user.username).first()

    if not db_user or not verify_password(user.password, db_user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({"sub": db_user.username})
    return {"access_token": token}

# ----------------------------------
# GENERATE
# ----------------------------------
@app.post("/generate")
def generate(request: PromptRequest, db: Session = Depends(get_db)):

    user = db.query(User).filter(User.username == request.username).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.generation_count >= MAX_FREE_RUNS:
        raise HTTPException(
            status_code=403,
            detail=f"Free tier limit reached ({MAX_FREE_RUNS} runs)"
        )

    user.generation_count += 1
    db.commit()

    # AI generation
    try:
        ai_output = generate_circuit_from_ai(request.prompt)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI generation failed: {str(e)}")

    # Build + simulate
    try:
        qc = build_dynamic_circuit(ai_output)
        simulation_data = execute_circuit(qc, request.mode)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Circuit execution failed: {str(e)}")

    # Research report
    metrics = {
        "depth": simulation_data["depth"],
        "gate_count": simulation_data["gate_count"]
    }

    research_report = generate_research_report(
        request.prompt,
        metrics,
        request.mode
    )

    # Save experiment
    new_experiment = Experiment(
        user_prompt=request.prompt,
        circuit_type="dynamic",
        qubits=ai_output["qubits"],
        measurement_results=json.dumps(simulation_data["counts"]),
        user_id=user.id
    )

    db.add(new_experiment)
    db.commit()

    return {
        "user": user.username,
        "remaining_free_runs": MAX_FREE_RUNS - user.generation_count,
        "measurement_results": simulation_data["counts"],
        "histogram_image": simulation_data["histogram"],
        "circuit_image": simulation_data["circuit"],
        "circuit_depth": simulation_data["depth"],
        "gate_count": simulation_data["gate_count"],
        "statevector": simulation_data["statevector"],
        "ai_explanation": ai_output.get("explanation"),
        "research_report": research_report
    }

# ----------------------------------
# USER ANALYTICS
# ----------------------------------
@app.get("/analytics/{username}")
def get_user_analytics(username: str, db: Session = Depends(get_db)):

    user = db.query(User).filter(User.username == username).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    experiments = db.query(Experiment).filter(
        Experiment.user_id == user.id
    ).all()

    total_runs = len(experiments)

    if total_runs == 0:
        return {
            "username": username,
            "total_experiments": 0,
            "remaining_free_runs": MAX_FREE_RUNS
        }

    avg_qubits = sum(e.qubits for e in experiments) / total_runs

    return {
        "username": username,
        "total_experiments": total_runs,
        "remaining_free_runs": MAX_FREE_RUNS - user.generation_count,
        "average_qubits_used": round(avg_qubits, 2)
    }

# ----------------------------------
# ADMIN PLATFORM STATS
# ----------------------------------
@app.get("/admin/stats")
def platform_stats(db: Session = Depends(get_db)):

    total_users = db.query(User).count()
    total_experiments = db.query(Experiment).count()

    most_used_prompt = db.query(
        Experiment.user_prompt,
        func.count(Experiment.user_prompt).label("count")
    ).group_by(Experiment.user_prompt).order_by(
        func.count(Experiment.user_prompt).desc()
    ).first()

    return {
        "total_users": total_users,
        "total_experiments": total_experiments,
        "most_used_prompt": most_used_prompt[0] if most_used_prompt else None
    }

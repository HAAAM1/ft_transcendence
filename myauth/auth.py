from fastapi import Cookie, Depends, FastAPI ,HTTPException, Response
from fastapi.security import OAuth2PasswordRequestForm
from database import Base, engine, get_db
from models import User, Session
from schemas import UserRegister
from security import hash_password_hash, verify_password, create_session, get_current_user
from config import ACCESS_SESSION_EXPIRE_MINUTES

Base.metadata.create_all(bind=engine)

app = FastAPI()

@app.post("/register")
def register_user(user: UserRegister, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.username == user.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="Username already exists")
    hashed_password = hash_password_hash(user.password)
    new_user = User(username=user.username, password_hash=hashed_password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "User registered successfully", "user_id": new_user.id , "username": new_user.username}

@app.post("/login")
def login(response: Response, form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    session_id = create_session(user.id, db)
    response.set_cookie(key="session_id", value=session_id, httponly=True , max_age=ACCESS_SESSION_EXPIRE_MINUTES * 60)
    return {"message": "Login successful", "user_id": user.id , "username": user.username}

@app.post("/logout")
def logout( response: Response, session_id: str | None = Cookie(default=None), db: Session = Depends(get_db)):
    if session_id:
        sess = db.query(Session).filter(Session.id == session_id).first()
        if sess:
            db.delete(sess)
            db.commit()
    response.delete_cookie("session_id")
    return {"message" : "Logged out"}
    
@app.get("/users/me")
def read_users_me(current_user: User = Depends(get_current_user)):
    return {"id": current_user.id, "username": current_user.username}

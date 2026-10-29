from auth.auth import app , User, Depends, HTTPException
from auth.auth import get_current_user , Session , get_db
from auth.schemas import UserPublic , UserUpdate

@app.get("/users/me" , response_model=UserPublic)
def read_users_me(current_user: User = Depends(get_current_user)):
    return  current_user

@app.put("/users/me", response_model=UserPublic)
def update_users_me( updates: UserUpdate, current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if updates.bio is not None:
        current_user.bio = updates.bio
    if updates.avatar_url is not None:
        current_user.avatar_url = updates.avatar_url

    db.commit()
    db.refresh(current_user)
    return current_user

@app.get("/users/{user_id}")
def get_user( user_id: int, current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.get("/users", response_model=list[UserPublic])
def list_users( current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(User).all()

from src.user.dtos import UserSchema,LoginSchema
from sqlalchemy.orm import Session
from src.user.models import UserModel
from fastapi import HTTPException,status,Request,BackgroundTasks
from pwdlib import PasswordHash
from src.utils.settings import settings
from datetime import datetime, timedelta
import jwt
from jwt.exceptions import InvalidTokenError
from src.utils.mail import send_email



password_hash = PasswordHash.recommended()


def get_password_hash(password):
    return password_hash.hash(password)

async def register(body: UserSchema, db: Session, bg_tasks: BackgroundTasks):

    is_user = db.query(UserModel).filter(UserModel.username == body.username).first()
    if is_user:
        raise HTTPException(status_code=400, detail="Username already exists")

    is_user = db.query(UserModel).filter(UserModel.email == body.email).first()
    if is_user:
        raise HTTPException(status_code=400, detail="Email already exists")

    hash_password = get_password_hash(body.password)

    new_user = UserModel(name=body.name, username=body.username, hash_password=hash_password, email=body.email)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    bg_tasks.add_task(send_email, [new_user.email])
    return new_user


def login_user(body: LoginSchema, db: Session):
    user = db.query(UserModel).filter(UserModel.username == body.username).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="You enter wrong username")

    is_password_correct = password_hash.verify(user.hash_password, body.password)
    if not is_password_correct:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Password is incorrect")
    exp_time =datetime.now() + timedelta(minutes=settings.EXP_TIME)
    token=jwt.encode({"_id": user.id, "exp": exp_time.timestamp()}, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    return {"token": token}



def is_authenticated(request: Request, db: Session):
    try:
        token = request.headers.get("Authorization")
        if not token:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token is missing")
        token = token.split(" ")[1] 
        data = jwt.decode(token, settings.SECRET_KEY,settings.ALGORITHM)

        user_id = data.get("_id")
        user = db.query(UserModel).filter(UserModel.id == user_id).first()
        if not user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
        return user
    except InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
import os
from dotenv import load_dotenv

load_dotenv()
ACCESS_SESSION_EXPIRE_MINUTES = int(os.getenv("ACCESS_SESSION_EXPIRE_MINUTES"))
from urllib.parse import quote_plus
from mongoengine import connect

username = quote_plus("novelty-ai")
password = quote_plus("zxcvbn123")
host = "120.79.23.19"
db = "ivr_db"
auth_source = "admin"  # 认证数据库

connect(
    db=db,
    host=f"mongodb://{username}:{password}@{host}/{db}?authSource={auth_source}"
)
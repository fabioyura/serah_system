from sqlalchemy import MetaData
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import DeclarativeMeta

# Base para os modelos do Admin DB
AdminBase: DeclarativeMeta = declarative_base(metadata=MetaData())

# Base para os modelos do User DB
UserBase: DeclarativeMeta = declarative_base(metadata=MetaData())
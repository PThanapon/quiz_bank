from sqlalchemy import String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column
from werkzeug.security import check_password_hash, generate_password_hash

engine = create_engine("sqlite:///data/auth.db")


class Base(DeclarativeBase):
    pass


class User(Base):
    """
    ORM model for user
    """
    __tablename__ = "user"

    username: Mapped[str] = mapped_column(String(), primary_key=True)
    hash: Mapped[str] = mapped_column(String(), nullable=False)


def check_user(username):
    """
    Check if username is in the database
    Args:
        username (str): username to check
    Returns:
        User | None: A User object if user exists, None otherwise
    """
    with Session(engine) as session:
        result = session.get(User, username)
    return result


def add_user(username, password):
    """
    Add user to the database
    Args:
        username (str): desired username.
        password (str): password to be hashed and stored.
    Returns:
        tuple:
            (True, None) on success
            (False, Str) if the username already exists, the string contain the error message
    """
    hashed = generate_password_hash(password)
    with Session(engine) as session:
        result = session.get(User, username)
        if result:
            return (False, "Username Taken")
        new_user = User(username=username, hash=hashed)
        session.add(new_user)
        session.commit()

    return (True, None)


def check_password(username, password):
    """
    Validate if the user password is correct
    Args:
        username (str): user's username.
        password (str): password to be validated
    Returns:
        tuple:
            (True, None) on success
            (False, Str) if username does not exist or the password is incorrec, the string contain the error message
    """
    with Session(engine) as session:
        result = session.get(User, username)
        if not result:
            return (False, "User not found")
        hashed = result.hash
        if check_password_hash(hashed, password):
            return (True, None)
        else:
            return (False, "Incorrect Password")


def remove_user(username, password):
    """
    Remove user from the database
    Returns:
        tuple:
            (True, None) on success
            (False, Str) if the password is incorrec, the string contain the error message
    """
    if check_password(username, password)[0]:
        with Session(engine) as session:
            result = session.get(User, username)
            session.delete(result)
            session.commit()
            return (True, None)
    else:
        return (False, "Incorrect Password")


if __name__ == "__main__":
    print(add_user("TP", "password"))
    print(add_user("TP", "password"))
    print(check_password("TP2", "password"))
    print(check_password("TP", "password2"))
    print(check_password("TP", "password"))
    print(remove_user("TP", "password2"))
    print(remove_user("TP", "password"))

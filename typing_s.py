from dataclasses import dataclass
from enum import StrEnum
from typing import List, Dict, Tuple, Union, Optional, Any, Literal, NamedTuple, TypedDict


def add(a: int, b: int) -> Tuple[int, int]:
    return a + b, a * b


x = add(4, 2)

# users: list[str] = ["Alice", "Bob"]
profile: dict[str, str | int | None] = {"name": "Alice", "city": "Moscow"}
coordinates: tuple[float, float] = (23.21, 45.25)


def str_format(value: str | None) -> str:
    return f"Результат: {value or 'пусто'}"


class StatusCode(StrEnum):
    ACTIVE = 'active'
    INACTIVE = 'inactive'
    PENDING = 'pending'


def set_status(status: Any):
    print(type(status))


set_status(status="123")
set_status(status=123)
set_status(status=dict())
set_status(status=list())
set_status(status=set())


# @dataclass(frozen=False)
# class User:
#     id: int
#     name: str
#     age: int
#
#
# users: List[User] = [User(id="123", name="Bob", age=20)]
# for user in users:
#     user_id = user.id
#     user.id = 2
#
# class User(NamedTuple):
#     id: int
#     name: str
#     age: int
#
#
# users: List[User] = [User(id=1, name="Bob", age=20)]
# for user in users:
#     user_id = user.id
#     print(user)
#
#
# class User(TypedDict):
#     id: int
#     name: str
#     age: int
#
#
# users: List[User] = [User(id=1, name="Bob", age=20)]
# user_1: User = {"id": 1, "name": "123", "age": 123}
# User(id=1, name="Bob", age=20)
# for user in users:
#     print(user['id'], user.id)
#     print(User(id=1, name="Bob", age=20) == {"id": 1, "name": "Bob", "age": 20})


from pydantic import BaseModel


class User(BaseModel):
    id: int
    name: str
    age: int


users: List[User] = [User(id=1, name="Bob", age=20)]
for user in users:
    user_id = user.id
    print(user.model_json_schema())
    print(user.model_dump())
    print(user.model_dump_json())
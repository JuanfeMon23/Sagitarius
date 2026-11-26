from enum import Enum

from sqlalchemy import Enum as SqlEnum


def str_enum(enum_class: type[Enum], name: str) -> SqlEnum:
    """Enum stored as varchar plus a CHECK named ck_<table>_<name> (no native PG enum)."""
    return SqlEnum(
        enum_class,
        name=name,
        native_enum=False,
        create_constraint=True,
        length=max(len(member.value) for member in enum_class),
        values_callable=lambda members: [member.value for member in members],
    )

from typing import cast
from typing import TypedDict

from sqlalchemy import bindparam
from sqlalchemy import text

from app import state
from app.constants import Privileges

READ_PARAMS = """\
    `u`.`id` AS `id`,
    `u`.`username` AS `username`,
    `u`.`privileges` AS `privileges`,
    `d`.`discord_id` AS `discord_id`
"""


class User(TypedDict):
    id: int
    username: str
    privileges: Privileges
    discord_id: str | None


async def fetch_one_from_discord_id(discord_id: int) -> User | None:
    query = f"""\
        SELECT {READ_PARAMS}
        FROM `users` `u`
        INNER JOIN `discord_oauth` `d`
        ON `u`.`id` = `d`.`user_id`
        WHERE `d`.`discord_id` = :discord_id
    """

    # discord_id is a varchar, and comparing it with a number cannot use its index.
    params = {"discord_id": str(discord_id)}
    rec = await state.read_database.fetch_one(query, params)

    if rec is None:
        return None

    return cast(User, rec)


async def fetch_all_from_discord_ids(discord_ids: list[int]) -> list[User]:
    query = text(
        f"""\
        SELECT {READ_PARAMS}
        FROM `users` `u`
        INNER JOIN `discord_oauth` `d`
        ON `u`.`id` = `d`.`user_id`
        WHERE `d`.`discord_id` IN :discord_ids
    """,
    ).bindparams(
        bindparam(
            "discord_ids",
            [str(discord_id) for discord_id in discord_ids],
            expanding=True,
        ),
    )

    rec = await state.read_database.fetch_all(query)
    return cast(list[User], rec)


async def fetch_all_supporters() -> list[User]:
    query = f"""\
        SELECT {READ_PARAMS}
        FROM `users` `u`
        INNER JOIN `discord_oauth` `d`
        ON `u`.`id` = `d`.`user_id`
        WHERE `u`.`privileges` & {Privileges.USER_DONOR}
    """

    rec = await state.read_database.fetch_all(query)
    return cast(list[User], rec)

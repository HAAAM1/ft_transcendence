from enum import StrEnum, auto


class FriendshipStatus(StrEnum):
    pending = auto()
    accepted = auto()


class FriendshipSort(StrEnum):
    asc = auto()
    desc = auto()


class FriendshipDirection(StrEnum):
    sent = auto()
    received = auto()

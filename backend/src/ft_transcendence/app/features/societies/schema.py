from datetime import datetime

from pydantic import field_validator
from sqlmodel import Field, SQLModel

from ft_transcendence.app.common.types import TrimmedStr
from ft_transcendence.app.features.societies.model import SocietyBase, SocietyRole


class SocietyCreate(SocietyBase):
    pass


class SocietyUpdate(SQLModel):
    name: TrimmedStr | None = Field(default=None, min_length=2, max_length=80)
    description: TrimmedStr | None = Field(default=None, max_length=500)
    is_public: bool | None = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str | None) -> str | None:
        if value is None:
            raise ValueError("Society name cannot be null")
        return value

    @field_validator("is_public")
    @classmethod
    def validate_is_public(cls, value: bool | None) -> bool | None:
        if value is None:
            raise ValueError("is_public cannot be null")
        return value


class SocietyRead(SocietyBase):
    id: int
    owner_id: int
    member_count: int
    post_count: int
    my_role: SocietyRole | None = None
    created_at: datetime
    updated_at: datetime


class PaginatedSocieties(SQLModel):
    societies: list[SocietyRead]
    cursor: str | None


class SocietyMemberAdd(SQLModel):
    account_id: int
    role: SocietyRole = SocietyRole.member


class SocietyMemberRoleUpdate(SQLModel):
    role: SocietyRole


class SocietyMemberAccountRead(SQLModel):
    account_id: int
    display_name: str
    avatar_url: str | None = None


class SocietyMemberRead(SQLModel):
    id: int
    society_id: int
    role: SocietyRole
    joined_at: datetime
    member: SocietyMemberAccountRead


class PaginatedSocietyMembers(SQLModel):
    members: list[SocietyMemberRead]
    cursor: str | None


class SocietyPostUpdate(SQLModel):
    content: TrimmedStr = Field(min_length=1, max_length=255)

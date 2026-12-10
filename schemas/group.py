from pydantic import BaseModel, ConfigDict, Field, field_validator


class GroupCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    members: list[str] = Field(min_length=1, max_length=500)

    @field_validator("members")
    @classmethod
    def validate_members(cls, members):
        names = [name.strip() for name in members]

        if any(not name for name in names):
            raise ValueError("Member names cannot be empty")

        if any(len(name) > 100 for name in names):
            raise ValueError("Member name is too long")

        if len(names) != len(set(names)):
            raise ValueError("Member names must be unique")

        return names


class GroupMemberResponse(BaseModel):
    id: int
    name: str

    model_config = ConfigDict(from_attributes=True)


class GroupResponse(BaseModel):
    id: int
    name: str
    members: list[str]

    member_details: list[GroupMemberResponse] = Field(
        default_factory=list
    )

    model_config = ConfigDict(from_attributes=True)
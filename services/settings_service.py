from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from models.user_settings import UserSettings
from schemas.user_settings import UserSettingsUpdate


def get_settings(db: Session, user_id: int):

    settings = db.scalar(
        select(UserSettings).where(
            UserSettings.user_id == user_id
        )
    )

    if settings is None:

        settings = UserSettings(user_id=user_id)

        db.add(settings)

        try:
            db.commit()
            db.refresh(settings)

        except IntegrityError:
            db.rollback()

            settings = db.scalar(
                select(UserSettings).where(
                    UserSettings.user_id == user_id
                )
            )

            if settings is None:
                raise

    return settings


def update_settings(
    db: Session,
    user_id: int,
    data: UserSettingsUpdate
):

    settings = get_settings(db, user_id)

    for key, value in data.model_dump().items():

        setattr(settings, key, value)

    db.commit()
    db.refresh(settings)

    return settings
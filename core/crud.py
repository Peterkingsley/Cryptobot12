from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from core.models import User, Group, Signal

async def get_or_create_user(session: AsyncSession, platform_id: str, username: str = None):
    result = await session.execute(select(User).where(User.platform_id == platform_id))
    user = result.scalars().first()
    if not user:
        user = User(platform_id=platform_id, username=username)
        session.add(user)
        await session.commit()
        await session.refresh(user)
    elif username and user.username != username:
        user.username = username
        await session.commit()
    return user

async def get_or_create_group(session: AsyncSession, tg_group_id: str, name: str = None):
    result = await session.execute(select(Group).where(Group.tg_group_id == tg_group_id))
    group = result.scalars().first()
    if not group:
        group = Group(tg_group_id=tg_group_id, name=name)
        session.add(group)
        await session.commit()
        await session.refresh(group)
    return group

async def create_signal(session: AsyncSession, **kwargs):
    signal = Signal(**kwargs)
    session.add(signal)
    await session.commit()
    await session.refresh(signal)
    return signal

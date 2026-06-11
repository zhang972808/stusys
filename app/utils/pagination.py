import math
from typing import TypeVar

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

T = TypeVar("T")


async def paginate(
    db: AsyncSession,
    stmt,
    page: int = 1,
    size: int = 20,
) -> dict:
    total = (await db.execute(select(func.count()).select_from(stmt.subquery()))).scalar() or 0
    pages = max(1, math.ceil(total / size))
    page = max(1, min(page, pages))
    offset = (page - 1) * size
    items = (await db.execute(stmt.limit(size).offset(offset))).all()
    return {"rows": items, "total": total, "page": page, "size": size, "pages": pages}

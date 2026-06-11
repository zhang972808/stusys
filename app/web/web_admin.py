from fastapi import APIRouter, Depends, Form, Request, UploadFile
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user, require_role
from app.models.user import User
from app.services import admin_service, student_service

router = APIRouter(prefix="/admin", tags=["页面-管理员"])


def _render(request: Request, template: str, **kwargs):
    ctx = {"current_user": getattr(request.state, "current_user", None)}
    ctx.update(kwargs)
    return request.app.state.templates.TemplateResponse(request, template, ctx)


@router.get("")
async def dashboard_page(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    stats = await admin_service.get_dashboard_stats(db)
    return _render(request, "admin/dashboard.html", stats=stats)


@router.get("/import-students")
async def import_page(
    request: Request,
    current_user: User = Depends(require_role("admin")),
):
    return _render(request, "admin/import.html")


@router.post("/import-students")
async def import_submit(
    request: Request,
    file: UploadFile,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    """Handle CSV file upload for batch student import."""
    if not file.filename or not file.filename.endswith(".csv"):
        return _render(request, "admin/import.html",
                        import_result={"created": 0, "skipped": 0,
                                       "errors": ["请上传 CSV 格式的文件"]})

    try:
        content = (await file.read()).decode("utf-8-sig")
    except UnicodeDecodeError:
        try:
            await file.seek(0)
            content = (await file.read()).decode("gbk")
        except Exception:
            return _render(request, "admin/import.html",
                            import_result={"created": 0, "skipped": 0,
                                           "errors": ["无法解析文件编码，请使用 UTF-8 或 GBK 编码"]})

    if not content.strip():
        return _render(request, "admin/import.html",
                        import_result={"created": 0, "skipped": 0,
                                       "errors": ["文件内容为空"]})

    result = await student_service.batch_import_students(db, content)
    await db.commit()
    return _render(request, "admin/import.html", import_result=result)

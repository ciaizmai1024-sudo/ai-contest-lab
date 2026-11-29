"""Catalog-backed course material centre using existing Portal login and static curriculum assets."""
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse

from ..services import material_library


def create_router(current_user, render, curriculum_root: str):
    router = APIRouter()
    root = Path(curriculum_root)
    catalog_path = root / "materials" / "catalog.json"

    def catalog():
        try:
            return material_library.load_catalog(catalog_path)
        except material_library.MaterialLibraryError as exc:
            raise HTTPException(status_code=503, detail="教材目录暂不可用") from exc

    def require_user(user):
        if user is None:
            return RedirectResponse("/?next=/materials/", status_code=303)
        return None

    @router.get("/materials/", response_class=HTMLResponse)
    def library_home(request: Request, user=Depends(current_user)):
        redirect = require_user(user)
        if redirect:
            return redirect
        doc = catalog()
        books = []
        for item in doc["materials"]:
            asset = material_library.asset_path(catalog_path, item, "pdf")
            books.append({**item, "available": bool(asset and asset.stat().st_size == item.get("size")
                                                      and material_library.sha256_file(asset) == item.get("sha256"))})
        return render(request, "material_library.html", user=user, books=books, notebooks=doc["notebooks"])

    @router.get("/materials/reader/{item_id}", response_class=HTMLResponse)
    def material_reader(item_id: str, request: Request, page: int = Query(1, ge=1), user=Depends(current_user)):
        redirect = require_user(user)
        if redirect:
            return redirect
        doc = catalog()
        item = material_library.find_material(doc, item_id)
        if item is None:
            raise HTTPException(status_code=404)
        path = material_library.asset_path(catalog_path, item, "pdf")
        if path is None or path.stat().st_size != item.get("size") or material_library.sha256_file(path) != item.get("sha256"):
            raise HTTPException(status_code=404, detail="教材文件缺失或完整性校验失败")
        page = min(page, int(item["pages"]))
        return render(request, "material_reader.html", user=user, material=item, page=page,
                      file_url=f"/materials/file/{item_id}")

    @router.get("/materials/file/{item_id}")
    def material_file(item_id: str, download: bool = False, user=Depends(current_user)):
        redirect = require_user(user)
        if redirect:
            return redirect
        doc = catalog()
        item = material_library.find_material(doc, item_id)
        if item is None:
            raise HTTPException(status_code=404)
        path = material_library.asset_path(catalog_path, item, "pdf")
        if path is None or path.stat().st_size != item.get("size") or material_library.sha256_file(path) != item.get("sha256"):
            raise HTTPException(status_code=404)
        return FileResponse(path, media_type="application/pdf", filename=path.name,
                            content_disposition_type="attachment" if download else "inline")

    @router.get("/materials/notebook/{item_id}")
    def notebook_download(item_id: str, user=Depends(current_user)):
        redirect = require_user(user)
        if redirect:
            return redirect
        doc = catalog()
        item = material_library.find_notebook(doc, item_id)
        if item is None:
            raise HTTPException(status_code=404)
        path = material_library.asset_path(catalog_path, item, "notebook")
        if (path is None or path.stat().st_size != item.get("size")
                or material_library.sha256_file(path) != item.get("sha256")):
            raise HTTPException(status_code=404)
        return FileResponse(path, media_type="application/x-ipynb+json", filename=path.name,
                            content_disposition_type="attachment")

    return router

"""Local, browser-computed visualization lessons. No student code is sent to Portal."""
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse

EXPERIMENTS = [
    ("numpy-array-shape", "数组与 shape", "把座位按排和列排好；shape描述每个方向有多少个位置。"),
    ("numpy-slicing", "索引与切片", "座位编号从0开始；切片包含start、不包含stop。"),
    ("numpy-axis", "二维数组与 axis", "axis=0沿行方向压缩，留下每列结果；axis=1留下每行结果。"),
    ("numpy-reshape", "reshape 与 flatten", "只改变摆放形状，元素总数和按行顺序不变。"),
    ("numpy-nan", "缺失值 NaN", "NaN表示数值缺失；普通mean会传播NaN，nanmean跳过缺失值。"),
    ("numpy-boolean", "布尔筛选", "像按分数线筛选学生：条件为True的值保留。"),
    ("numpy-argsort", "argsort 排名", "先得到排序后的座位索引，再按索引取出对应成绩。"),
    ("numpy-csv", "读取简单CSV", "把分隔文本逐行拆成表格；真实复杂CSV建议用Pandas read_csv。"),
]


def create_router(current_user, render):
    router = APIRouter()

    @router.get("/visual-lab/", response_class=HTMLResponse)
    def visual_lab_home(request: Request, user=Depends(current_user)):
        if user is None:
            return RedirectResponse("/?next=/visual-lab/", status_code=303)
        return render(request, "visual_lab.html", user=user, experiments=EXPERIMENTS, selected=None)

    @router.get("/visual-lab/{experiment_id}", response_class=HTMLResponse)
    def visual_lab_experiment(experiment_id: str, request: Request, user=Depends(current_user)):
        if user is None:
            return RedirectResponse("/?next=/visual-lab/", status_code=303)
        selected = next((e for e in EXPERIMENTS if e[0] == experiment_id), None)
        if selected is None:
            raise HTTPException(status_code=404)
        return render(request, "visual_lab.html", user=user, experiments=EXPERIMENTS, selected=selected)

    return router

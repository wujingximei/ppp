"""组装 FastAPI 应用，依赖各业务路由，由 Uvicorn 或测试客户端加载。"""

import logging
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api import auth, users, projects, tasks, comments, statistics

app = FastAPI(title="TaskFlow · 接口实验室", version="1.0",
              swagger_ui_parameters={"persistAuthorization": False})
logger = logging.getLogger("uvicorn.error")


@app.middleware("http")
async def check_request(request: Request, call_next):
    """拒绝跨站写请求和普通表单提交，开发和部署均用同源代理。"""
    if request.method in ("POST", "PATCH", "DELETE", "PUT"):
        site = request.headers.get("sec-fetch-site")
        if site in ("cross-site", "same-site"):
            return JSONResponse({"detail": "请通过同源页面操作"}, status_code=403)
        if request.method != "DELETE" and request.url.path != "/api/auth/logout":
            kind = request.headers.get("content-type", "").split(";")[0]
            if kind != "application/json":
                return JSONResponse({"detail": "请使用 JSON"}, status_code=415)
    response = await call_next(request)
    logger.info("%s %s → %s", request.method, request.url.path, response.status_code)
    return response


for module in (auth, users, projects, tasks, comments, statistics):
    app.include_router(module.router, prefix="/api")

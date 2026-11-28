import asyncio
import json
import os
from pathlib import Path
from typing import Any, AsyncIterator, Dict
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import FileResponse, Response, StreamingResponse

router = APIRouter(prefix='/bench-console')
ASSETS = Path(__file__).resolve().parent / 'device_console' / 'bench'

# 当前活跃的台架连接
sessions: Dict[str, Dict[str, Any]] = {}


def _check_origin(request: Request) -> None:
    # Host 含页面端口，按当前请求动态校验同源
    origin = request.headers.get('origin')
    host = request.headers.get('host')
    expected = f'{request.url.scheme}://{host}' if host else None
    if not origin or origin != expected:
        raise HTTPException(status_code=403, detail='origin rejected')


@router.get('/')
async def bench_index() -> FileResponse:
    index = ASSETS / 'index.html'
    if not index.is_file():
        raise HTTPException(status_code=404, detail='console not found')
    return FileResponse(index)


@router.get('/wifi-telemetry')
async def wifi_telemetry(request: Request) -> StreamingResponse:
    host = os.getenv('TVC_BENCH_HOST', '192.168.4.1')
    port = int(os.getenv('TVC_BENCH_PORT', '8767'))

    try:
        reader, writer = await asyncio.wait_for(
            asyncio.open_connection(host, port),
            timeout=1.0,
        )
    except (OSError, asyncio.TimeoutError) as exc:
        raise HTTPException(status_code=503, detail='bench device unavailable') from exc

    sid = uuid4().hex
    sessions[sid] = {'writer': writer, 'lock': asyncio.Lock()}

    async def event_stream() -> AsyncIterator[str]:
        try:
            transport = json.dumps(
                {'type': 'transport', 'session': sid},
                ensure_ascii=True,
                allow_nan=False,
            )
            yield f'data: {transport}\n\n'

            while True:
                if await request.is_disconnected():
                    break
                try:
                    line = await reader.readline()
                except asyncio.CancelledError:
                    # 请求断开时取消设备读取，由 finally 清理连接
                    raise
                if not line:
                    break
                if len(line) > 2048:
                    continue
                try:
                    payload = json.loads(line)
                except (json.JSONDecodeError, UnicodeDecodeError):
                    continue
                if not isinstance(payload, dict):
                    continue
                if payload.get('type') not in ('state', 'config', 'ack'):
                    continue
                try:
                    data = json.dumps(payload, ensure_ascii=True, allow_nan=False)
                except (TypeError, ValueError):
                    continue
                yield f'data: {data}\n\n'
        finally:
            sessions.pop(sid, None)
            writer.close()

    return StreamingResponse(event_stream(), media_type='text/event-stream')


@router.post('/wifi-command/{sid}')
async def wifi_command(sid: str, request: Request) -> Response:
    _check_origin(request)
    session = sessions.get(sid)
    if session is None:
        raise HTTPException(status_code=410, detail='session not found')

    body = await request.body()
    if (
        len(body) <= 1
        or len(body) > 240
        or not body.endswith(b'\n')
        or b'\n' in body[:-1]
    ):
        raise HTTPException(status_code=400, detail='invalid command body')

    try:
        async with session['lock']:
            session['writer'].write(body)
            await session['writer'].drain()
    except OSError as exc:
        raise HTTPException(status_code=502, detail='bench write failed') from exc
    return Response(status_code=204)


@router.post('/wifi-close/{sid}')
async def wifi_close(sid: str, request: Request) -> Response:
    _check_origin(request)
    session = sessions.get(sid)
    if session is None:
        raise HTTPException(status_code=410, detail='session not found')
    session['writer'].close()
    return Response(status_code=204)


@router.get('/{asset:path}')
async def bench_asset(asset: str) -> FileResponse:
    root = ASSETS.resolve()
    target = (root / asset).resolve()
    try:
        target.relative_to(root)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail='asset not found') from exc
    if not target.is_file():
        raise HTTPException(status_code=404, detail='asset not found')

    media_type = 'text/javascript' if target.suffix.lower() == '.mjs' else None
    return FileResponse(target, media_type=media_type)

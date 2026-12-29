"""WebSocket 聊天客户端: 连接后拉取历史消息, 输入内容回车发送"""

import asyncio
import json

import websockets

SERVER_URL = 'ws://172.21.30.140:9000'


async def receiver(ws):
    # 一直等待服务端推送(在线人数 / 历史消息 / 聊天消息)
    async for raw_msg in ws:
        data = json.loads(raw_msg)

        if data.get('type') == 'online_count':
            print(f'\n[在线人数] {data.get("count")}')
        elif data.get('type') == 'reg_history':
            history = data.get('data', [])
            print(f'\n[历史消息] 共 {len(history)} 条')
            for item in history:
                print(f'  {item.get("username")}: {item.get("content")}')
        else:
            print(f'\n[{data.get("username")}] {data.get("content")}')


async def sender(ws, username):
    while True:
        text = await asyncio.to_thread(input, '>>> ')
        if text.strip() in ('exit', 'quit'):
            await ws.close()
            return
        await ws.send(json.dumps({
            'username': username,
            'content': text
        }, ensure_ascii=False))


async def main():
    username = await asyncio.to_thread(input, '请输入用户名(回车默认 匿名用户): ')
    username = username.strip() or '匿名用户'

    async with websockets.connect(SERVER_URL) as ws:
        print(f'已连接 {SERVER_URL}, 输入内容回车发送, 输入 exit 退出')
        # 主动向服务端要一次历史消息
        await ws.send(json.dumps({'type': 'reg_history'}))
        await asyncio.gather(receiver(ws), sender(ws, username))


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, asyncio.CancelledError):
        print('已退出')

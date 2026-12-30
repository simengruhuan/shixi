"""
HTTP/HTTPS
websocket
SSE
"""

import asyncio
import websockets # 用来实现 websocket 服务端
import json
from typing import Set

# 全局集合 B端 C端  b2b  b2c
connected_clients: Set[websockets.ServerConnection]= set()  # String connected_clients = true;

# 消息保存
message_history = []

# 历史消息 最大存储条数
MAX_HISTORY = 300

from websockets.protocol import State # protocol 协议 http://  https://  ws://
async def safe_send(ws: websockets.ServerConnection, payload: str):

    if ws.state != State.OPEN:
        return

    try:
        await  ws.send(payload)
    except Exception as e:
        print(f'发送信息时异常 {ws.remote_address}: {e}')


async def broadcast_online():
    # 广播在线人数，把当前在线客户端总数推送给所有连接的用户
    pkg = json.dumps({
        'type': 'online_count',
        'count': len(connected_clients)
    }, ensure_ascii=False)

    for cli in connected_clients:
        await safe_send(cli, pkg)


async def handle_client(ws: websockets.ServerConnection):

    # 打印客户端 IP 和端口号，提示新客户接入
    print(f'客户端接入: {ws.remote_address}')

    connected_clients.add(ws)

    await broadcast_online()

    try:
        # 异步循环读取客户端发送的消息，客户端断开会自动退出循环
        async for raw_msg in ws:
            print(f'收到 【{ws.remote_address}】: {raw_msg}')
            try:
                receive_data = json.loads(raw_msg) # dict  , JSON string ==> JSON
            except json.JSONDecodeError:
                receive_data = {
                    'username': '匿名',
                    'content': raw_msg
                }

            if receive_data.get('type') == 'req_history':
                # 组装历史消息数据包
                history_pkg = json.dumps({
                    'type': 'req_history',
                    'data': message_history
                }, ensure_ascii=False)
                await safe_send(ws, history_pkg)
                continue

            chat_msg = {
                'type': 'chat',
                'username': receive_data.get('username', '匿名用户'),
                'content': receive_data.get('content', '')
            }

            message_history.append(chat_msg) # 301
            if len(message_history) > MAX_HISTORY:
                message_history.pop(0) # 300

            send_json = json.dumps(chat_msg, ensure_ascii=False) # str

            for client in connected_clients:
                await safe_send(client, send_json)

    except websockets.exceptions.ConnectionClosedError as e:
        print(f'客户端连接断开 {e}')
    finally:
        connected_clients.discard(ws)
        await broadcast_online()




async def main():
    async with websockets.serve(handle_client, host='0.0.0.0', port=9000):
        print(f'websocket 服务启动: ws://0.0.0.0:9000') # win: win + R => cmd ==> ipconfig ; mac/Linux: ifconfig ==> en0 
        await asyncio.Future() # 永久阻塞，维持服务不退出，等待客户端连接



if '__main__' == __name__:
    asyncio.run(main())

# 1.试运行 ws 服务
# 2.AI 一个前端聊天界面，联调 ws 服务。 明确前后端统一的传参 。
# 3.小组成员加入同一个人的热点，ipconfig 四个人在前端服务中连接的 ws 服务都是同一个人的。

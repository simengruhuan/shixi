"""
1.打开 https://www.buchouwang.com/
2.点击 新闻中心
3.F12/审查元素/检查 - Network/网络 - Fetch/XHR
4.Ctrl + R / F5 刷新网页
5.在Fetch/XHR 下找 getNewsList?PageNum......... 这个接口
6.右键 copy - Copy as cUrl
7.打开 https://spiderTools.cn/#/cUrl2Request
8.粘贴 copy 的内容, 复制 页面右侧的 python 源码

9. 新建 requirements.txt (如果不存在), 添加 requests==2.34.2
   > pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/
"""

import requests

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                  '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'application/json, text/plain, */*',
    'Referer': 'https://www.buchouwang.com/',
}

url = 'https://www.buchouwang.com/stage-api/website/getNewsList'
params = {
    'PageNum': 1,
    'PageSize': 10,
}

# 请求可能较慢或站点不可达, 加超时避免卡死
response = requests.get(url, headers=headers, params=params, timeout=10)

print(response.text)
print(response)

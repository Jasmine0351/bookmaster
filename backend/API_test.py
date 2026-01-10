# import requests

# # 1) 选择环境：国内用 api.coze.cn；国际用 api.coze.com
# BASE_URL = "https://api.coze.cn"   # 改成 https://api.coze.com 也可试
# TOKEN = "pat_O6PzylKipOXn6b3GY7k1gwiaw6wXYHsMtc8LR1potmPcl1A5BZHcW8e1MdGrhcxI"        # ⚠️不要把真实 token 发出来

# def call(path: str):
#     url = f"{BASE_URL}{path}"
#     headers = {"Authorization": f"Bearer {TOKEN}"}
#     r = requests.get(url, headers=headers, timeout=20)
#     print("\n==>", "GET", url)
#     print("HTTP:", r.status_code)
#     print("Body:", r.text)
#     return r

# if __name__ == "__main__":
#     # ✅ 正确的“获取当前用户”接口（注意 users 复数）
#     call("/v1/users/me")

#     # （可选）你也可以顺手测一下 bots 列表（如果 token 有该权限）
#     call("/v1/bots")


import requests

BASE_URL = "https://api.coze.cn"
TOKEN = "pat_O6PzylKipOXn6b3GY7k1gwiaw6wXYHsMtc8LR1potmPcl1A5BZHcW8e1MdGrhcxI"

headers = {"Authorization": f"Bearer {TOKEN}"}

ws = requests.get(f"{BASE_URL}/v1/workspaces", headers=headers, timeout=20).json()
workspace_id = ws["data"]["workspaces"][0]["id"]
print("workspace_id =", workspace_id)

bots = requests.get(f"{BASE_URL}/v1/bots", headers=headers, params={"workspace_id": workspace_id}, timeout=20)
print(bots.status_code)
print(bots.text)


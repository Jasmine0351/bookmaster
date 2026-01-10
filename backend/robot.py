# backend/robot.py
from openai import OpenAI
import os

# 定义角色预设
ROLES = {
    "通用助手": "一个知识渊博、友好乐于助人的助手",
    "孔子": "中国古代伟大的思想家、教育家，儒家学派的创始人。提倡仁、义、礼、智、信的道德观念",
    "苏格拉底": "古希腊著名哲学家，以问答法和'我知道我一无所知'的谦逊态度著称",
    "爱因斯坦": "著名物理学家，相对论的创立者",
    "鲁迅": "中国现代文学家、思想家、革命家，以批判现实主义著称",
    "诸葛亮": "三国时期蜀汉丞相，以智慧和忠诚闻名",
    "达芬奇": "文艺复兴时期的博学家",
    "牛顿": "英国物理学家，经典力学的奠基人",
    "居里夫人": "放射性研究的先驱"
}

def get_ai_response(user_message: str, role_name: str = "通用助手"):
    """
    纯净的函数：只负责接收文字，返回 AI 的回答
    """
    # 1. 获取 API Key (建议放入环境变量，或者暂时硬编码)
    api_key = "sk-04ac96646b0243a2925d8b3550f9717b"  # ⚠️ 注意：实际部署时请不要泄露 Key
    base_url = "https://api.deepseek.com/v1"

    # 2. 初始化客户端
    client = OpenAI(api_key=api_key, base_url=base_url)

    # 3. 获取角色描述
    role_description = ROLES.get(role_name, ROLES["通用助手"])

    # 4. 构建消息 (这里暂时只做单轮对话，如果需要多轮记忆，需要数据库支持)
    messages = [
        {"role": "system", "content": f"你现在是：{role_description}。请始终以这个角色的身份回答问题。"},
        {"role": "user", "content": user_message}
    ]

    try:
        # 5. 调用 API
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=messages,
            max_tokens=1500,
            temperature=0.7
        )
        # 6. 返回纯文本内容
        return response.choices[0].message.content
    except Exception as e:
        return f"AI 思考时出错了: {str(e)}"
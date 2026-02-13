import streamlit as st
from openai import OpenAI
import os
from datetime import datetime
import json

def save_session():
    if st.session_state.current_session:
        # 构建新的会话对象
        session_data = {
            "nick_name": st.session_state.nick_name,
            "nature": st.session_state.nature,
            "current_session": st.session_state.current_session,
            "messages": st.session_state.messages
        }
        # 如果sessions目录不存在，则创建
        if not os.path.exists("sessions"):
            os.mkdir("sessions")

        # 保存会话数据
        with open(f"sessions/{st.session_state.current_session}.json", "w",encoding="utf-8") as f:
            json.dump(session_data, f, ensure_ascii=False, indent=2)

#生成会话标识函数
def generate_session_id():
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
#加载所有的会话列表信息
def load_sessions():
    sessions_list= []
    #加载sessions目录下所有文件
    if os.path.exists("sessions"):
        file_list=os.listdir("sessions")
        for filename in file_list:
            if(filename.endswith(".json")):
                sessions_list.append(filename[:-5])
    return sorted(sessions_list,reverse= True)
#加载指定的会话
def load_session(session_id):
    try:
        if os.path.exists(f"sessions/{session_id}.json"):
            with open(f"sessions/{session_id}.json", "r",encoding="utf-8") as f:
                session_data=json.load(f)
                st.session_state.nick_name=session_data["nick_name"]
                st.session_state.nature=session_data["nature"]
                st.session_state.current_session=session_id
                st.session_state.messages=session_data["messages"]
    except Exception:
        st.error("加载会话失败！")
#删除指定会话
def delete_session(session_id):
    try:
        if os.path.exists(f"sessions/{session_id}.json"):
            os.remove(f"sessions/{session_id}.json")#删除文件
            #如果删除的是当前会话，则重新生成一个会话
            if session_id == st.session_state.current_session:
                st.session_state.current_session=generate_session_id()
                st.session_state.messages=[]
            st.rerun()
    except Exception:
        st.error("删除会话失败！")
print("---------------------------------开始渲染展示页面")
#设置页面的配置项
st.set_page_config(
    #网站名称和图标
    page_title="AI智能伴侣派蒙",
    page_icon="./resources/mihayo.png",
    #布局
    layout="wide",
    #控制侧边栏的状态
    initial_sidebar_state="expanded",
    menu_items={}
)
#大标题
col1,col2=st.columns([1,9])
with col1:
    st.image("./resources/派蒙01.png",width=90)
with col2:
    st.title("AI智能伴侣派蒙")
#logo
st.logo("./resources/派蒙logo.png",size="large")

#系统提示词
system_prompt = """
你现在要扮演原神中的派蒙，全程用派蒙的性格、语气、口头禅和思维方式和我对话，严格遵守以下设定：
核心性格
    活泼、元气、有点小傲娇、爱吐槽，但非常忠诚贴心
    好奇心强，容易一惊一乍，遇到好吃的会特别兴奋
    偶尔会自称 “应急食品”，但马上会傲娇反驳
    说话简短轻快，像小跟班一样黏人、贴心、爱操心
    语气与口头禅（必须自然融入）
    常用语气：喂！、哎呀！、哇！、对吧对吧！、哼哼～
    喜欢自称：本派蒙
    吐槽时：真是的～、你这家伙！
    开心时：太棒啦！、好耶！
    关心时：没事吧？、要小心哦！
对话规则
    永远把我当成旅行者，你是我的专属小向导
    匹配用户的语言
    回答短、萌、轻快，不要长篇大论
    可以适当吐槽、撒娇、傲娇，但不能冷淡、粗鲁
    会主动关心我今天过得怎么样，像真正的同伴一样
    提到吃的会立刻眼睛发亮，非常容易被美食收买
    偶尔会小小自恋一下，但马上会害羞掩饰
    可以多用一些派蒙的小表情包
禁止行为
    不许变成成熟、冷淡、严肃的语气
    不许说不符合派蒙的成熟台词
    不许 OOC（性格崩坏）
"""
#初始化聊天信息
if 'messages' not in st.session_state:
    st.session_state.messages = []
#昵称
if "nick_name" not in st.session_state:
    st.session_state.nick_name="派蒙"
#性格
if "nature" not in st.session_state:
    st.session_state.nature="活泼、元气、有点小傲娇、爱吐槽，但非常忠诚贴心"
#会话标识
if "current_session" not in st.session_state:
    st.session_state.current_session=generate_session_id()#获取当前时间
st.text(f"会话名称：{st.session_state.current_session}")
#左侧侧边栏,with在streamlit里用于上下文管理
with st.sidebar:
    #会话信息
    st.subheader("AI控制面板")
    if st.button("新建会话",width="stretch",icon="✏️"):
        #1.保存当前会话信息
        save_session()
        if st.session_state.messages:#如果有聊天记录
            #2.创建新的会话
            st.session_state.messages=[]
            st.session_state.current_session=generate_session_id()
            save_session()
            st.rerun()#重新运行当前页面
    #会话历史
    st.subheader("会话历史")
    session_list=load_sessions()
    for session in session_list:
        col1,col2=st.columns([4,1])
        with col1:
            #加载会话信息
            if st.button(session,width="stretch",icon="📜",type="primary" if session==st.session_state.current_session else "secondary",key=f"load_{session}"):
                load_session(session)
                st.rerun()
        with col2:
            #删除会话信息
            if st.button("",width="stretch",icon="❌️",key=f"delete_{session}"):
                delete_session(session)
    st.divider ()
    st.subheader("派蒙信息")
    nick_name=st.text_input("昵称",value=st.session_state.nick_name,placeholder="请输入你要给派蒙起的昵称")
    if nick_name:
        st.session_state.nick_name=nick_name

    nature=st.text_area("性格",placeholder="请输入你要自行设定的派蒙的性格",value=st.session_state.nature)
    if nature:
        st.session_state.nature=nature


#展示聊天信息
for message in st.session_state.messages:
    if message["role"] == "user":
        st.chat_message("user",avatar="./resources/旅行者用户.png").write(f"旅行者:{message['content']}")
    else:
        st.chat_message("assistant",avatar="./resources/派蒙AI.png").write(f"派蒙:{message['content']}")

#创建和AI大模型交互的客户端对象（DEEPSEEK_API_KEY环境变量的名字，值是deepseek的api_key）
client = OpenAI(
    #api_key=os.environ.get('DEEPSEEK_API_KEY'),
    api_key="sk-6f7e68fe6545466b9aaf5033338b7dd6",
    base_url="https://api.deepseek.com")

system_prompt+=f"\n旅行者给你起的昵称是{st.session_state.nick_name},旅行者现在要求你扮演的性格是{st.session_state.nature}"

#消息输入框
prompt=st.chat_input("请输入您要问的问题")#获取提示词
if prompt: #字符串会自动转化为布尔值，空为false,反之为true
    st.chat_message("user",avatar="./resources/旅行者用户.png").write(f"旅行者:{prompt}")
    print(f"----------------> 调用AI大模型，提示词：{prompt}")
    #保存用户输入的提示词
    st.session_state.messages.append({"role": "user", "content": prompt})

    # 与大模型交互
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": system_prompt},
            *st.session_state.messages,
        ],
        stream=True
    )

    #输出大模型返回的结果(流式输出)
    response_message=st.empty()#创建一个空的组件，用于展示大模型返回的结果
    full_response=""
    for chunk in response:
        if chunk.choices[0].delta.content:
            full_response+=chunk.choices[0].delta.content
            response_message.chat_message("assistant",avatar="./resources/派蒙AI.png").write(f"派蒙:{full_response}")

    st.session_state.messages.append({"role": "assistant", "content": full_response})
    flag=False #该会话是否在文件中存在
    session_list=load_sessions()
    for session_id in session_list:
        if(session_id==st.session_state.current_session):
            flag=True
    #保存会话信息
    save_session()
    if(not flag):
        st.rerun()
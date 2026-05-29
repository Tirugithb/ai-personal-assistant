import streamlit as st
import json
import os
from agent import PersonalAgent
import time


if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "current_chat_index" not in st.session_state:
    st.session_state.current_chat_index = 0


def stream_text(text, delay=0.02):

    placeholder = st.empty()
    streamed = ""

    for char in text:
        streamed += char
        placeholder.markdown(streamed)
        time.sleep(delay)

    return streamed

# =====================================
# PAGE CONFIG
# =====================================

st.set_page_config(
    page_title="AI Personal Agent",
    layout="wide"
)

# =====================================
# CSS
# =====================================

st.markdown("""
<style>

hr {display:none;}

.block-container {
    padding-top:2rem;
    padding-bottom:90px;
}

section[data-testid="stSidebar"] button {
    width:100%;
    text-align:left;
}

[data-testid="stChatInput"]{
    transform: translateY(20px);
}

</style>
""", unsafe_allow_html=True)

# =====================================
# FILE STORAGE
# =====================================

CHAT_FILE = "chat_history.json"

if not os.path.exists(CHAT_FILE):
    with open(CHAT_FILE,"w") as f:
        json.dump([],f)

def load_chats():

    try:
        with open(CHAT_FILE,"r") as f:
            return json.load(f)
    except:
        return []

def save_chats(chats):
    with open(CHAT_FILE,"w") as f:
        json.dump(chats,f,indent=2)

# =====================================
# AGENT
# =====================================

agent = PersonalAgent()

# =====================================
# SESSION STATE
# =====================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "chat_history" not in st.session_state:
    st.session_state.chat_history = load_chats()

if "chat_saved" not in st.session_state:
    st.session_state.chat_saved = False

if "current_chat_index" not in st.session_state:   # NEW
    st.session_state.current_chat_index = None

if "page" not in st.session_state:
    st.session_state.page = "chat"

# =====================================
# SIDEBAR
# =====================================

st.sidebar.markdown("## 🧠 Agent")

# NEW CHAT
if st.sidebar.button("➕ New chat"):

    st.session_state.messages = []
    st.session_state.chat_saved = False
    st.session_state.current_chat_index = None

    st.rerun()

if st.sidebar.button("🖥 Operations"):
    st.session_state.page = "operations"

# NAVIGATION
if st.sidebar.button("📋 Tasks"):
    st.session_state.page = "tasks"

if st.sidebar.button("🚨 Alerts"):
    st.session_state.page = "alerts"

if st.sidebar.button("📊 Analytics"):
    st.session_state.page = "analytics"

# NEW PAGES
if st.sidebar.button("⚙ Automation"):
    st.session_state.page = "automation"

if st.sidebar.button("📜 Activity"):
    st.session_state.page = "activity"

st.sidebar.divider()
st.sidebar.markdown("### Chats")

# =====================================
# CHAT LIST
# =====================================

for i, chat in enumerate(st.session_state.chat_history):

    title = "New Chat"

    for msg in chat:
        if msg["role"] == "user":
            title = msg["content"][:35]
            break

    col1,col2 = st.sidebar.columns([5,1])

    if col1.button(title, key=f"chat_{i}"):

        st.session_state.messages = chat.copy()
        st.session_state.chat_saved = True
        st.session_state.current_chat_index = i   # FIX
        st.session_state.page = "chat"

        st.rerun()

    if col2.button("🗑", key=f"del_{i}"):

        st.session_state.chat_history.pop(i)
        save_chats(st.session_state.chat_history)

        st.rerun()

# =====================================
# LOAD MEMORY
# =====================================

try:
    with open("memory.json","r") as f:
        memory = json.load(f)
except:
    memory = {}
    steps = []

    try:
        with open("memory.json", "r") as f:
            memory = json.load(f)
            steps = memory.get("active_plan", [])
    except:
        pass


steps = memory.get("active_plan", [])

# =====================================
# MAIN TITLE
# =====================================

st.markdown("## AI Personal Agent")

# =====================================
# CHAT PAGE
# =====================================

if st.session_state.page == "chat":

    for msg in st.session_state.messages:
        st.chat_message(msg["role"]).write(msg["content"])

    prompt = st.chat_input("Ask anything...")

    if prompt:

        st.chat_message("user").write(prompt)

        st.session_state.messages.append({
            "role":"user",
            "content":prompt
        })

        response = agent.process(prompt)

        if isinstance(response,str):
            assistant_msg = response

        elif isinstance(response,dict) and response.get("type")=="task":
            title = response.get("title","Task created")
            assistant_msg = f"🧠 Task created: {title}"

        elif isinstance(response,dict) and "draft" in response:
            assistant_msg = response["draft"]

        else:
            assistant_msg = str(response)

        # st.chat_message("assistant").write(assistant_msg)
        # if isinstance(assistant_msg, list) or isinstance(assistant_msg, dict):
        with st.chat_message("assistant"):

            thinking = st.empty()
            thinking.markdown("🤖 *Thinking...*")

            if isinstance(assistant_msg, (list, dict)):

                thinking.empty()
                st.json(assistant_msg)

            else:

                thinking.empty()
                stream_text(assistant_msg)

        st.session_state.messages.append({
            "role":"assistant",
            "content":assistant_msg
        })

        # =====================================
        # SAVE / UPDATE CHAT
        # =====================================

        if st.session_state.current_chat_index is None:

            # create new chat
            st.session_state.chat_history.insert(
                0,
                st.session_state.messages.copy()
            )

            st.session_state.current_chat_index = 0
            st.session_state.chat_saved = True

        else:

            # update existing chat
            index = st.session_state.current_chat_index
            # st.session_state.chat_history[index] = st.session_state.messages.copy()
            index = st.session_state.current_chat_index

            # Ensure chat_history list exists
            if "chat_history" not in st.session_state:
                st.session_state.chat_history = []

            # If index exists → update
            if index < len(st.session_state.chat_history):
                st.session_state.chat_history[index] = st.session_state.messages.copy()

            # Otherwise → create new chat
            else:
                st.session_state.chat_history.append(st.session_state.messages.copy())

        save_chats(st.session_state.chat_history)

# =====================================
# TASK PAGE
# =====================================

elif st.session_state.page == "tasks":

    st.subheader("📋 Active Tasks")

    if steps:

        for step in steps:

            icon = "✅" if step["status"]=="completed" else "⬜"

            st.write(
                f"{icon} Step {step['step_number']} — {step['description']}"
            )

    else:
        st.info("No tasks")

# =====================================
# ALERTS PAGE
# =====================================

elif st.session_state.page == "alerts":

    st.subheader("🚨 Alerts")

    pending = [s for s in steps if s["status"]!="completed"]

    if pending:
        st.warning(f"{len(pending)} pending tasks")
    else:
        st.success("No alerts")

# =====================================
# ANALYTICS PAGE
# =====================================

elif st.session_state.page == "analytics":


    st.subheader("📊 Agent Analytics")

    total = len(steps)
    completed = sum(
        1 for s in steps if s["status"]=="completed"
    )

    col1,col2 = st.columns(2)

    col1.metric("Total Tasks",total)
    col2.metric("Completed Tasks",completed)

# =====================================
# AUTOMATION PAGE
# =====================================

elif st.session_state.page == "automation":

    st.subheader("⚙ Automation Tools")

    from tools.tool_executor import execute_tool

    st.write("Run automation tools from the dashboard.")

    # Device Status
    if st.button("Check Device Status"):
        devices = execute_tool("device_status")
        st.write(devices)

    st.divider()

    # Run Script
    script_name = st.text_input("Run Python Script")

    if st.button("Run Script"):
        result = execute_tool("run_script", script_name)
        st.write(result)

    # =====================================
    # STEP 13 — FULL AUTONOMOUS EXECUTION
    # =====================================

    st.divider()

    st.subheader("🤖 Autonomous Plan Execution")

    if st.button("▶ Execute Full Plan"):

        from engine.execution_engine import run_full_execution

        results = run_full_execution()

        for r in results:
            st.write(r)

# =====================================
# ACTIVITY PAGE
# =====================================

elif st.session_state.page == "activity":

    st.subheader("📜 Agent Activity")

    try:

        with open("agent_logs.json","r") as f:
            logs = json.load(f)

        if logs:

            for log in logs[::-1]:
                st.write(log)

        else:

            st.info("No activity yet")

    except:

        st.info("No log file found")

# =====================================
# OPERATIONS DASHBOARD
# =====================================

elif st.session_state.page == "operations":

    st.subheader("🖥 AI Operations Dashboard")

    # Agent health
    col1, col2, col3 = st.columns(3)

    col1.metric("Agent Status", "Running")

    try:
        with open("memory.json", "r") as f:
            memory = json.load(f)

        plan_status = memory.get("plan_status", "none")

    except:
        plan_status = "unknown"

    col2.metric("Plan Status", plan_status)

    # Device count
    from tools.tool_executor import execute_tool

    try:
        devices = execute_tool("get_devices")

        device_text = devices.get("devices", "")

        device_lines = device_text.splitlines()

        device_count = max(len(device_lines) - 1, 0)

    except:
        device_count = 0

    col3.metric("Connected Devices", device_count)

    st.divider()

    # Active Plan
    st.subheader("📋 Active Plan")

    steps = memory.get("active_plan", [])

    if steps:

        for step in steps:

            icon = "✅" if step["status"] == "completed" else "⬜"

            st.write(
                f"{icon} Step {step['step_number']} — {step['description']}"
            )

    else:
        st.info("No active plan")

    st.divider()

    # Recent Activity
    st.subheader("📜 Recent Agent Activity")

    try:

        with open("agent_logs.json", "r") as f:
            logs = json.load(f)

        for log in logs[-10:][::-1]:
            st.write(log)

    except:
        st.info("No activity recorded")

    st.divider()

    # Device Farm Status
    st.subheader("📱 Device Farm")

    if st.button("Refresh Device List"):

        devices = execute_tool("get_devices")

        if isinstance(devices, dict):
            st.text(devices.get("devices", "No devices"))
        else:
            st.text(devices)

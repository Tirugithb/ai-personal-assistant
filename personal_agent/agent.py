import sys
import json
import requests
from logger import log_interaction
from memory import load_memory, save_memory
from history import (
    add_to_history,
    get_last_agent_message,
    load_history,
    clear_history
)
from datetime import datetime
from tools.tool_executor import execute_tool
from tools.tool_router import route_tool
from engine.execution_engine import run_execution_cycle

class PersonalAgent:

    def __init__(self):
        self.memory = load_memory()
        self.model = "llama3"  # change here if needed

    # ================= MAIN ENTRY =================

    def process(self, user_input):
        text = user_input.lower().strip()

        # 1️⃣ SYSTEM COMMANDS
        system_response = self._handle_system_commands(text)
        if system_response:
            return system_response

        # 2️⃣ GREETING
        if text in ["hello", "hi", "hey"]:
            return {
                "intent": "greeting",
                "draft": "Hello. Automation tools are ready. What would you like to run?",
                "next_steps": [],
                "risk_level": "low"
            }

        # 3️⃣ RISK CONFIRMATION (ONLY IF PENDING)
        confirmation_response = self._handle_risk_confirmation(user_input)
        if confirmation_response:
            return confirmation_response

        # 4️⃣ MEMORY UPDATES
        memory_response = self._handle_memory_updates(user_input, text)
        if memory_response:
            return memory_response

        # 5️⃣ PLAN CONTROL COMMANDS
        approval_response = self._handle_plan_approval(text)
        if approval_response:
            return approval_response

        show_plan = self._handle_show_active_plan(text)
        if show_plan:
            return show_plan

        complete_step = self._handle_complete_step(text)
        if complete_step:
            return complete_step

        next_step = self._handle_next_step(text)
        if next_step:
            return next_step

        # 6️⃣ SCHEDULING / TRACKING
        due_date_response = self._handle_set_due_date(text)
        if due_date_response:
            return due_date_response

        urgent_response = self._handle_show_urgent_tasks(text)
        if urgent_response:
            return urgent_response

        overdue_response = self._handle_show_overdue_tasks(text)
        if overdue_response:
            return overdue_response

        focus_response = self._handle_focus_today(text)
        if focus_response:
            return focus_response

        health_response = self._handle_plan_health(text)
        if health_response:
            return health_response

        daily_response = self._handle_daily_summary(text)
        if daily_response:
            return daily_response

        # =====================================
        # 🔥 7️⃣ PLANNING ENGINE (FIRST PRIORITY)
        # =====================================
        planning_response = self._handle_task_planning(user_input)
        if planning_response:
            return planning_response

        # =====================================
        # 🔥 8️⃣ TOOL ROUTER
        # =====================================
        tool_decision = route_tool(user_input)

        if tool_decision and isinstance(tool_decision, dict):

            tool = tool_decision.get("tool")
            args = tool_decision.get("args")

            if tool:
                result = execute_tool(tool, args)

                draft = result

                if isinstance(result, dict):
                    draft = json.dumps(result, indent=2)

                return {
                    "intent": "tool_execution",
                    "draft": draft,
                    "next_steps": [],
                    "risk_level": "low"
                }

        # =====================================
        # 🔥 9️⃣ RISK ENGINE (AFTER PLANNING)
        # =====================================
        risk_level = self._classify_risk(text)

        if risk_level in ["high", "medium"]:
            self.memory["last_risk_level"] = risk_level
            self.memory["risk_pending_confirmation"] = True
            self.memory["risk_original_command"] = user_input
            save_memory(self.memory)

            if risk_level == "high":
                return {
                    "intent": "high_risk_operation",
                    "draft": "This action is classified as HIGH RISK. Type: CONFIRM HIGH RISK",
                    "next_steps": ["CONFIRM HIGH RISK"],
                    "risk_level": "high"
                }

            if risk_level == "medium":
                return {
                    "intent": "medium_risk_operation",
                    "draft": "This action is classified as MEDIUM RISK. Type: CONFIRM",
                    "next_steps": ["CONFIRM"],
                    "risk_level": "medium"
                }

        # 🔟 STORE HISTORY
        add_to_history("user", user_input)

        # 1️⃣1️⃣ FOLLOWUPS
        followup_response = self._handle_followups(text)
        if followup_response:
            return followup_response

        # 1️⃣2️⃣ SUMMARIZATION
        self._summarize_history_if_needed()

        # 1️⃣3️⃣ EXECUTION ENGINE
        if "run plan" in text or "execute plan" in text:
            result = run_execution_cycle()

            return {
                "intent": "execute_plan",
                "draft": str(result),
                "next_steps": [],
                "risk_level": "low"
            }

        # 1️⃣4️⃣ FINAL AI RESPONSE
        return self._generate_reply(user_input)

    # ================= SYSTEM COMMANDS =================
    def _handle_system_commands(self, text):

        if text == "show history":
            history = load_history()
            formatted = "\n".join(
                [f"{msg['role'].upper()}: {msg['content']}" for msg in history]
            )
            return {
                "intent": "show_history",
                "draft": formatted if formatted else "No conversation history found.",
                "next_steps": [],
                "risk_level": "low"
            }

        if text == "reset history":
            clear_history()
            return {
                "intent": "reset_history",
                "draft": "Conversation history cleared.",
                "next_steps": [],
                "risk_level": "low"
            }

        return None

    # ================= MEMORY UPDATES =================

    def _handle_memory_updates(self, user_input, text):

        if text.startswith("set my greeting to"):
            new_value = user_input[len("set my greeting to"):].strip()
            self.memory["greeting"] = new_value
            save_memory(self.memory)
            return {
                "intent": "update_memory",
                "draft": f"Greeting updated to '{new_value}'",
                "next_steps": [],
                "risk_level": "low"
            }

        if text.startswith("set my signoff to"):
            new_value = user_input[len("set my signoff to"):].strip()
            self.memory["signoff"] = new_value
            save_memory(self.memory)
            return {
                "intent": "update_memory",
                "draft": "Signoff updated.",
                "next_steps": [],
                "risk_level": "low"
            }

        if text.startswith("set tone to"):
            new_value = text.replace("set tone to", "", 1).strip()
            self.memory["tone"] = new_value
            save_memory(self.memory)
            return {
                "intent": "update_memory",
                "draft": f"Tone updated to '{new_value}'",
                "next_steps": [],
                "risk_level": "low"
            }

        if text.startswith("set reply length to"):
            new_value = text.replace("set reply length to", "", 1).strip()
            self.memory["reply_length"] = new_value
            save_memory(self.memory)
            return {
                "intent": "update_memory",
                "draft": f"Reply length updated to '{new_value}'",
                "next_steps": [],
                "risk_level": "low"
            }

        return None

    # ================= FOLLOWUPS =================

    def _handle_followups(self, text):

        if text in ["make it shorter", "shorten it"]:
            last_message = get_last_agent_message()
            if last_message:
                shortened_prompt = f"Make this shorter:\n\n{last_message}"
                return self._call_llm(shortened_prompt, intent="modify_previous")

        if text == "make it professional":
            last_message = get_last_agent_message()
            if last_message:
                professional_prompt = f"Rewrite this in a professional tone:\n\n{last_message}"
                return self._call_llm(professional_prompt, intent="modify_previous")

        return None

    # ================= AI REPLY =================

    def _generate_reply(self, user_input):

        greeting = self.memory.get("greeting", "Hello")
        signoff = self.memory.get("signoff", "")
        tone = self.memory.get("tone", "professional")
        length = self.memory.get("reply_length", "short")

        history = load_history()
        summary = self.memory.get("history_summary", "")

        conversation = ""

        if summary:
            conversation += f"SUMMARY OF PREVIOUS CONVERSATION:\n{summary}\n\n"

        for msg in history[-6:]:
            if msg["role"] == "user":
                conversation += f"USER: {msg['content']}\n"

        system_instruction = f"""
        You are an AI automation agent and task manager.

        Your responsibilities:
        - Execute automation tools
        - Manage tasks and plans
        - Monitor devices
        - Provide concise responses

        Behavior rules:
        - Be concise and direct.
        - Do NOT generate emails unless explicitly asked.
        - Do NOT create fictional tasks.
        - Respond like a technical assistant.

        Tone setting:
        - professional = formal workplace tone
        - casual = friendly but still workplace appropriate (NO slang)

        Reply length setting:
        - short = 2 to 4 sentences maximum
        - long = detailed but concise, no more than 10 sentences

        STRICT RULES:
        - Do NOT include greeting.
        - Do NOT include signature.
        - Do NOT include subject line.
        - Do NOT say "Here is a draft".
        - Do NOT add extra commentary.
        - Generate ONLY the main body of the message.
        - Keep language professional even when casual tone is selected.
        """

        prompt = f"""
{system_instruction}

Conversation so far:
{conversation}

User: {user_input}

Generate the best response.
"""

        # return self._call_llm(prompt, greeting, signoff)
        return self._call_llm(prompt)

    # ================= HISTORY SUMMARIZATION =================
    def _summarize_history_if_needed(self):
        history = load_history()

        # Only summarize if history is long
        if len(history) < 12:
            return

        old_messages = history[:-6]  # summarize older messages
        recent_messages = history[-6:]

        summary_text = ""
        for msg in old_messages:
            summary_text += f"{msg['role']}: {msg['content']}\n"

        summarize_prompt = f"""
        You are compressing conversation memory.

        STRICT RULES:
        - Do NOT add greeting.
        - Do NOT add introduction text.
        - Do NOT say "Here is a summary".
        - Do NOT add commentary.
        - Write only the summary content.
        - Keep it under 8 sentences.
        - Focus on user preferences, tone settings, and important decisions.

        Conversation:
        {summary_text}
        """

        summary_response = self._call_llm(
            summarize_prompt,
            greeting="",
            signoff="",
            intent="summarize"
        )

        summary_body = summary_response["draft"].strip()

        # Save summary in memory
        self.memory["history_summary"] = summary_body
        save_memory(self.memory)

        # Replace old history with recent only
        from history import save_history
        save_history(recent_messages)

    # ================= LLM CALL =================

    def _call_llm(self, prompt, intent="reply_message"):

        import requests

        try:
            response = requests.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False
                }
            )

            result = response.json()
            ai_text = result.get("response", "").strip()

        except Exception as e:
            ai_text = f"Error connecting to local AI: {str(e)}"

        # 🔥 CLEAN RESPONSE (IMPORTANT)
        draft = ai_text.strip()

        # ❌ Remove unwanted formal text
        remove_words = ["Hello", "Regards", "Dear", "Thank you"]
        for word in remove_words:
            draft = draft.replace(word, "")

        draft = draft.strip()

        add_to_history("agent", draft)

        return {
            "intent": intent,
            "draft": draft,
            "next_steps": [],  # ✅ cleaned
            "risk_level": "low"
        }

    # ================= TASK PLANNING =================
    #
    # def _handle_task_planning(self, user_input):
    #
    #     planning_keywords = ["plan", "organize", "prepare", "build", "create strategy"]
    #
    #     if not any(keyword in user_input.lower() for keyword in planning_keywords):
    #         return None
    #
    #     planning_prompt = f"""
    #     You are an AI task planning engine.
    #
    #     STRICT OUTPUT RULES:
    #     - Do NOT add greeting.
    #     - Do NOT add introduction text.
    #     - Do NOT say "Here is the plan".
    #     - Do NOT add commentary.
    #     - Do NOT add conclusion text.
    #     - Return ONLY numbered steps.
    #     - Each step must be clear and actionable.
    #     - No markdown formatting.
    #     - No bold text.
    #     - No extra symbols.
    #     - Maximum 10 steps.
    #
    #     Task:
    #     {user_input}
    #     """
    #
    #     # response = self._call_llm(
    #     #     planning_prompt,
    #     #     greeting="",
    #     #     signoff="",
    #     #     intent="task_planning"
    #     # )
    #     response = self._call_llm(
    #         planning_prompt,
    #         intent="task_planning"
    #     )
    #
    #     # Store generated plan temporarily
    #     self.memory["pending_plan"] = response["draft"]
    #     self.memory["plan_status"] = "pending_approval"
    #     save_memory(self.memory)
    #
    #     return {
    #         "intent": "task_planning",
    #         "draft": response["draft"],
    #         "next_steps": ["Review plan", "Approve execution"],
    #         "risk_level": "medium"
    #     }
    def _handle_task_planning(self, user_input):

        planning_keywords = ["plan", "organize", "prepare", "build", "create strategy"]

        if not any(keyword in user_input.lower() for keyword in planning_keywords):
            return None

        planning_prompt = f"""
        You are an AI task planning engine.

        STRICT OUTPUT RULES:
        - Do NOT add greeting.
        - Do NOT add introduction text.
        - Do NOT say "Here is the plan".
        - Do NOT add commentary.
        - Do NOT add conclusion text.
        - Return ONLY numbered steps.
        - Each step must be clear and actionable.
        - No markdown formatting.
        - No bold text.
        - No extra symbols.
        - Maximum 10 steps.

    Task:
    {user_input}
    """

        response = self._call_llm(
            planning_prompt,
            intent="task_planning"
        )

        # ✅ SAFE EXTRACTION
        plan_text = response.get("draft", "").strip()

        # ❗ VALIDATION (VERY IMPORTANT)
        if not plan_text or not any(char.isdigit() for char in plan_text):
            return {
                "intent": "planning_failed",
                "draft": "Failed to generate a valid plan. Please try again.",
                "next_steps": [],
                "risk_level": "low"
            }

        # ✅ SAVE TO MEMORY (FINAL FIX)
        self.memory["pending_plan"] = plan_text
        self.memory["plan_status"] = "pending_approval"
        save_memory(self.memory)

        return {
            "intent": "task_planning",
            "draft": plan_text,
            "next_steps": ["Approve plan"],
            "risk_level": "medium"
        }

    # ================= PLAN APPROVAL =================

    def _handle_plan_approval(self, text):

        if text.strip().lower() != "approve plan":
            return None

        if self.memory.get("plan_status") != "pending_approval":
            return {
                "intent": "approval_error",
                "draft": "No plan is pending approval.",
                "next_steps": [],
                "risk_level": "low"
            }

        pending_plan = self.memory.get("pending_plan", "")

        if not pending_plan:
            return {
                "intent": "approval_error",
                "draft": "No plan data found.",
                "next_steps": [],
                "risk_level": "low"
            }

        steps = []
        step_counter = 1

        for line in pending_plan.split("\n"):
            line = line.strip()

            # ✅ Robust detection (IMPORTANT FIX)
            if line and (line[0].isdigit() or line.startswith(tuple(str(i) for i in range(10)))):
                steps.append({
                    "step_number": step_counter,
                    "description": line,
                    "due_date": None,
                    "status": "pending"
                })

                step_counter += 1

        # ❗ SAFETY CHECK
        if not steps:
            return {
                "intent": "approval_error",
                "draft": "Failed to parse plan steps.",
                "next_steps": [],
                "risk_level": "low"
            }

        # ✅ SAVE ACTIVE PLAN
        self.memory["active_plan"] = steps
        self.memory["plan_status"] = "approved"
        self.memory["pending_plan"] = ""
        save_memory(self.memory)

        return {
            "intent": "plan_approved",
            "draft": "Plan approved and activated.",
            "next_steps": ["Show active plan"],
            "risk_level": "low"
        }
    # ================= SHOW ACTIVE PLAN =================

    def _handle_show_active_plan(self, text):

        if text.strip().lower() != "show active plan":
            return None

        if self.memory.get("plan_status") != "approved":
            return {
                "intent": "no_active_plan",
                "draft": "No active plan found.",
                "next_steps": [],
                "risk_level": "low"
            }

        steps = self.memory.get("active_plan", [])
        output = ""

        total_steps = len(steps)
        completed_count = 0
        today = datetime.today().date()

        for step in steps:

            if step["status"] == "completed":
                completed_count += 1

            status_symbol = "[✔]" if step["status"] == "completed" else "[ ]"
            due_display = ""
            urgency_flag = ""

            if step["due_date"]:
                due_date_obj = datetime.strptime(step["due_date"], "%Y-%m-%d").date()
                days_remaining = (due_date_obj - today).days

                if days_remaining < 0:
                    urgency_flag = " 🔴 OVERDUE"
                    due_display = f" (Overdue by {abs(days_remaining)} days)"
                elif days_remaining <= 3:
                    urgency_flag = " 🟠 URGENT"
                    due_display = f" (Due: {step['due_date']} | {days_remaining} days left)"
                else:
                    urgency_flag = " 🟢 ON TRACK"
                    due_display = f" (Due: {step['due_date']} | {days_remaining} days left)"

            output += f"{status_symbol} Step {step['step_number']}: {step['description']}{due_display}{urgency_flag}\n"

        progress_percent = round((completed_count / total_steps) * 100, 2) if total_steps > 0 else 0

        output += f"\nProgress: {progress_percent}% completed"

        return {
            "intent": "show_active_plan",
            "draft": output.strip(),
            "next_steps": [],
            "risk_level": "low"
        }
    # ================= COMPLETE STEP =================

    def _handle_complete_step(self, text):

        if not text.lower().startswith("complete step"):
            return None

        if self.memory.get("plan_status") != "approved":
            return {
                "intent": "no_active_plan",
                "draft": "No active plan to complete steps from.",
                "next_steps": [],
                "risk_level": "low"
            }

        try:
            step_number = int(text.lower().replace("complete step", "").strip())
        except:
            return {
                "intent": "invalid_step",
                "draft": "Please specify a valid step number.",
                "next_steps": [],
                "risk_level": "low"
            }

        steps = self.memory.get("active_plan", [])

        if step_number < 1 or step_number > len(steps):
            return {
                "intent": "invalid_step",
                "draft": "Step number out of range.",
                "next_steps": [],
                "risk_level": "low"
            }

        steps[step_number - 1]["status"] = "completed"

        self.memory["active_plan"] = steps
        save_memory(self.memory)

        return {
            "intent": "step_completed",
            "draft": f"Step {step_number} marked as completed.",
            "next_steps": ["Show active plan"],
            "risk_level": "low"
        }

    # ================= NEXT STEP =================

    def _handle_next_step(self, text):

        if text.strip().lower() != "next step":
            return None

        if self.memory.get("plan_status") != "approved":
            return {
                "intent": "no_active_plan",
                "draft": "No approved plan found.",
                "next_steps": [],
                "risk_level": "low"
            }

        steps = self.memory.get("active_plan", [])

        for step in steps:
            if step["status"] != "completed":
                return {
                    "intent": "next_step",
                    "draft": f"Next step:\nStep {step['step_number']}: {step['description']}",
                    "next_steps": [f"Complete step {step['step_number']}"],
                    "risk_level": "low"
                }

        return {
            "intent": "plan_completed",
            "draft": "All steps are completed. Plan finished.",
            "next_steps": [],
            "risk_level": "low"
        }

    # ================= SET DUE DATE =================

    def _handle_set_due_date(self, text):

        if not text.startswith("set due date step"):
            return None

        if self.memory.get("plan_status") != "approved":
            return {
                "intent": "no_active_plan",
                "draft": "No approved plan found.",
                "next_steps": [],
                "risk_level": "low"
            }

        parts = text.split()

        try:
            step_number = int(parts[4])
            due_date = parts[5]
        except:
            return {
                "intent": "invalid_due_date_format",
                "draft": "Use format: set due date step <number> YYYY-MM-DD",
                "next_steps": [],
                "risk_level": "low"
            }

        steps = self.memory.get("active_plan", [])

        if step_number < 1 or step_number > len(steps):
            return {
                "intent": "invalid_step",
                "draft": "Step number out of range.",
                "next_steps": [],
                "risk_level": "low"
            }

        steps[step_number - 1]["due_date"] = due_date

        self.memory["active_plan"] = steps
        save_memory(self.memory)

        return {
            "intent": "due_date_set",
            "draft": f"Due date set for Step {step_number} → {due_date}",
            "next_steps": ["Show active plan"],
            "risk_level": "low"
        }

    # ================= SHOW URGENT TASKS =================

    def _handle_show_urgent_tasks(self, text):

        if text.strip().lower() != "show urgent tasks":
            return None

        if self.memory.get("plan_status") != "approved":
            return {
                "intent": "no_active_plan",
                "draft": "No approved plan found.",
                "next_steps": [],
                "risk_level": "low"
            }

        steps = self.memory.get("active_plan", [])
        today = datetime.today().date()

        urgent_output = ""
        found = False

        for step in steps:

            if step["status"] == "completed":
                continue

            if step["due_date"]:
                due_date_obj = datetime.strptime(step["due_date"], "%Y-%m-%d").date()
                days_remaining = (due_date_obj - today).days

                if days_remaining <= 3 and days_remaining >= 0:
                    urgent_output += f"Step {step['step_number']}: {step['description']} (Due in {days_remaining} days)\n"
                    found = True

        if not found:
            urgent_output = "No urgent tasks found."

        return {
            "intent": "show_urgent_tasks",
            "draft": urgent_output.strip(),
            "next_steps": [],
            "risk_level": "low"
        }

    # ================= SHOW OVERDUE TASKS =================

    def _handle_show_overdue_tasks(self, text):

        if text.strip().lower() != "show overdue tasks":
            return None

        if self.memory.get("plan_status") != "approved":
            return {
                "intent": "no_active_plan",
                "draft": "No approved plan found.",
                "next_steps": [],
                "risk_level": "low"
            }

        steps = self.memory.get("active_plan", [])
        today = datetime.today().date()

        overdue_output = ""
        found = False

        for step in steps:

            if step["status"] == "completed":
                continue

            if step["due_date"]:
                due_date_obj = datetime.strptime(step["due_date"], "%Y-%m-%d").date()
                days_remaining = (due_date_obj - today).days

                if days_remaining < 0:
                    overdue_output += f"Step {step['step_number']}: {step['description']} (Overdue by {abs(days_remaining)} days)\n"
                    found = True

        if not found:
            overdue_output = "No overdue tasks found."

        return {
            "intent": "show_overdue_tasks",
            "draft": overdue_output.strip(),
            "next_steps": [],
            "risk_level": "medium"
        }

    # ================= PRIORITY ENGINE =================

    def _handle_focus_today(self, text):

        if text.strip().lower() not in ["what should i focus on today", "focus today"]:
            return None

        if self.memory.get("plan_status") != "approved":
            return {
                "intent": "no_active_plan",
                "draft": "No approved plan found.",
                "next_steps": [],
                "risk_level": "low"
            }

        steps = self.memory.get("active_plan", [])
        today = datetime.today().date()

        overdue = []
        urgent = []
        upcoming = []

        for step in steps:

            if step["status"] == "completed":
                continue

            if step["due_date"]:
                due_date_obj = datetime.strptime(step["due_date"], "%Y-%m-%d").date()
                days_remaining = (due_date_obj - today).days

                if days_remaining < 0:
                    overdue.append((abs(days_remaining), step))

                elif days_remaining <= 3:
                    urgent.append((days_remaining, step))

                else:
                    upcoming.append((days_remaining, step))

        # Sort lists
        overdue.sort()
        urgent.sort()
        upcoming.sort()

        priority_list = []

        # Add in order: overdue → urgent → upcoming
        for _, step in overdue:
            priority_list.append(step)

        for _, step in urgent:
            priority_list.append(step)

        for _, step in upcoming:
            priority_list.append(step)

        if not priority_list:
            return {
                "intent": "focus_today",
                "draft": "All tasks are completed or no deadlines set.",
                "next_steps": [],
                "risk_level": "low"
            }

        output = "Top priorities today:\n\n"

        for step in priority_list[:3]:
            output += f"Step {step['step_number']}: {step['description']}\n"

        return {
            "intent": "focus_today",
            "draft": output.strip(),
            "next_steps": [],
            "risk_level": "medium"
        }

    # ================= SAFE RESUME =================

    def _resume_without_risk(self, command):

        original_classifier = self._classify_risk
        original_flag = self.memory.get("risk_pending_confirmation", False)

        try:
            # Disable risk classification
            self._classify_risk = lambda x: "low"

            # Ensure confirmation flag is OFF
            self.memory["risk_pending_confirmation"] = False
            save_memory(self.memory)

            return self.process(command)

        finally:
            # Restore classifier
            self._classify_risk = original_classifier

            # Ensure confirmation flag remains off
            self.memory["risk_pending_confirmation"] = False
            save_memory(self.memory)

    # ================= RISK CLASSIFICATION =================

    def _classify_risk(self, text):

        text = text.lower()

        high_risk_keywords = [
            "delete", "remove all", "wipe", "drop database",
            "transfer", "send money", "shutdown", "format",
            "erase", "destroy"
        ]

        medium_risk_keywords = [
            "book", "schedule", "register",
            "submit", "apply", "cancel"
        ]

        # High Risk Detection
        for word in high_risk_keywords:
            if word in text:
                return "high"

        # Medium Risk Detection
        for word in medium_risk_keywords:
            if word in text:
                return "medium"

        return "low"

    # ================= RISK CONFIRMATION =================

    def _handle_risk_confirmation(self, text):

        # If no risk is pending → allow normal flow
        if not self.memory.get("risk_pending_confirmation", False):
            return None

        last_risk = self.memory.get("last_risk_level")
        user_input = text.strip().upper()

        # ---------------- HIGH RISK CONFIRM ----------------
        if last_risk == "high" and user_input == "CONFIRM HIGH RISK":
            original_command = self.memory.get("risk_original_command", "")

            self.memory["risk_pending_confirmation"] = False
            self.memory["risk_original_command"] = ""
            save_memory(self.memory)

            return self._resume_without_risk(original_command)

        # ---------------- MEDIUM RISK CONFIRM ----------------
        if last_risk == "medium" and user_input == "CONFIRM":
            original_command = self.memory.get("risk_original_command", "")

            self.memory["risk_pending_confirmation"] = False
            self.memory["risk_original_command"] = ""
            save_memory(self.memory)

            return self._resume_without_risk(original_command)

        # ---------------- BLOCK ANYTHING ELSE ----------------
        return {
            "intent": "risk_confirmation_required",
            "draft": f"Pending {last_risk.upper()} risk action. Please confirm before new commands.",
            "next_steps": ["CONFIRM HIGH RISK" if last_risk == "high" else "CONFIRM"],
            "risk_level": last_risk
        }

    # ================= PLAN HEALTH =================

    def _handle_plan_health(self, text):

        if text.strip().lower() != "show plan health":
            return None

        if self.memory.get("plan_status") != "approved":
            return {
                "intent": "no_active_plan",
                "draft": "No approved plan found.",
                "next_steps": [],
                "risk_level": "low"
            }

        steps = self.memory.get("active_plan", [])
        today = datetime.today().date()

        total_steps = len(steps)
        completed = 0
        overdue = 0
        urgent = 0

        for step in steps:

            if step["status"] == "completed":
                completed += 1
                continue

            if step["due_date"]:
                due_date = datetime.strptime(step["due_date"], "%Y-%m-%d").date()
                days_remaining = (due_date - today).days

                if days_remaining < 0:
                    overdue += 1
                elif days_remaining <= 3:
                    urgent += 1

        completion_rate = round((completed / total_steps) * 100, 2) if total_steps else 0

        # Simple health score model
        health_score = 100
        health_score -= overdue * 20
        health_score -= urgent * 10
        health_score -= (100 - completion_rate) * 0.3

        health_score = max(0, round(health_score))

        # Risk classification
        if overdue > 0:
            risk = "HIGH"
        elif urgent > 2:
            risk = "MEDIUM"
        else:
            risk = "LOW"

        report = f"""
    Plan Health Report

    Total Steps: {total_steps}
    Completed: {completed}
    Overdue: {overdue}
    Urgent: {urgent}

    Completion Rate: {completion_rate}%
    Risk Level: {risk}
    Health Score: {health_score}/100
    """

        return {
            "intent": "plan_health",
            "draft": report.strip(),
            "next_steps": [],
            "risk_level": "low"
        }

    # ================= DAILY SUMMARY =================

    def _handle_daily_summary(self, text):

        if text.strip().lower() != "daily summary":
            return None

        if self.memory.get("plan_status") != "approved":
            return {
                "intent": "no_active_plan",
                "draft": "No active plan found.",
                "next_steps": [],
                "risk_level": "low"
            }

        steps = self.memory.get("active_plan", [])
        today = datetime.today().date()

        overdue_tasks = []
        urgent_tasks = []

        for step in steps:

            if step["status"] == "completed":
                continue

            if step["due_date"]:
                due_date = datetime.strptime(step["due_date"], "%Y-%m-%d").date()
                days_remaining = (due_date - today).days

                if days_remaining < 0:
                    overdue_tasks.append(
                        f"Step {step['step_number']}: {step['description']} (Overdue by {abs(days_remaining)} days)"
                    )

                elif days_remaining <= 3:
                    urgent_tasks.append(
                        f"Step {step['step_number']}: {step['description']} (Due in {days_remaining} days)"
                    )

        # Build summary
        report = "Daily Execution Summary\n\n"

        report += "Overdue Tasks:\n"
        report += "\n".join(overdue_tasks) if overdue_tasks else "None"
        report += "\n\n"

        report += "Urgent Tasks:\n"
        report += "\n".join(urgent_tasks) if urgent_tasks else "None"
        report += "\n\n"

        # Focus suggestion
        focus = overdue_tasks[0] if overdue_tasks else urgent_tasks[0] if urgent_tasks else "No immediate priorities."

        report += f"Top Priority:\n{focus}\n\n"

        return {
            "intent": "daily_summary",
            "draft": report.strip(),
            "next_steps": [],
            "risk_level": "low"
        }

    def handle_personal_chat(self, text):

        # 🔴 Safety check (very important)
        sensitive_words = [
            "yedipinchadam", "sad", "angry", "fight", "cry", "problem"
        ]

        if any(word in text.lower() for word in sensitive_words):
            return {
                "intent": "manual_required",
                "draft": "⚠ Personal message. Reply manually.",
                "next_steps": [],
                "risk_level": "high"
            }

        # 🟢 Human-like reply prompt
        prompt = f"""
    You are Tiru replying to your wife on WhatsApp.

    Style:
    - Casual Telugu + English mix
    - Very natural
    - Short replies (1–2 lines)
    - Friendly tone
    - Use simple words
    - Use emojis sometimes 😊

    Examples:
    Did you eat? → Yeah just ate 😊 what about you?
    Where are you? → Office lo unna, almost done
    Why late? → Konchem work ekkuva ayindi

    Now reply to this message:

    {text}
    """

        return self._call_llm(prompt)

# ================= CLI ENTRY =================

def main():
    if len(sys.argv) < 2:
        print("Usage: python agent.py \"your request\"")
        return

    user_input = sys.argv[1]

    agent = PersonalAgent()
    agent_output = agent.process(user_input)

    log_interaction(user_input, agent_output)

    print(json.dumps(agent_output, indent=2))


if __name__ == "__main__":
    main()
import os
import csv
import io

import streamlit as st

try:
    import openai
except ImportError:
    openai = None

from backend.db import init_db, save_candidate, list_candidates
from backend.screening import QUESTIONS, llm_score_responses


def chat_with_assistant(message: str) -> str:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or openai is None:
        return "LLM not configured. Set OPENAI_API_KEY to enable the assistant."

    openai.api_key = api_key
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    try:
        response = openai.ChatCompletion.create(
            model=model,
            messages=[{"role": "user", "content": message}],
            temperature=0.25,
            max_tokens=300,
        )
        return response["choices"][0]["message"]["content"].strip()
    except Exception as exc:
        return f"Chat failed: {exc}"


def candidate_csv(items):
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["id", "name", "email", "score", "summary", "created_at"])
    for item in items:
        writer.writerow([
            item.get("id"),
            item.get("name"),
            item.get("email"),
            item.get("score"),
            item.get("summary"),
            item.get("created_at"),
        ])
    return buffer.getvalue()


def load_config():
    return {
        "chat_enabled": bool(os.getenv("OPENAI_API_KEY") and openai is not None),
        "admin_user": os.getenv("ADMIN_USER", "admin"),
        "admin_pass": os.getenv("ADMIN_PASS", "changeme"),
    }


def main():
    st.set_page_config(page_title="Smart Recruitment Chatbot", layout="wide")
    init_db()
    config = load_config()

    st.sidebar.title("Navigation")
    page = st.sidebar.radio("Choose page", ["Screening", "Admin"])

    if page == "Screening":
        st.markdown("# Smart Recruitment Chatbot")
        st.markdown(
            "Use this page to screen candidates, collect their responses, and ask the AI assistant for help."  # noqa: E501
        )

        left, right = st.columns([2, 1])

        with left:
            st.subheader("Candidate Screening")
            with st.form(key="candidate_form"):
                name = st.text_input("Name")
                email = st.text_input("Email")
                responses = {}
                for q in QUESTIONS:
                    responses[q["id"]] = st.text_area(q["text"], key=q["id"])
                submitted = st.form_submit_button("Submit Candidate")
                if submitted:
                    score, matches, summary = llm_score_responses(responses)
                    save_candidate(name or "", email or "", score, summary, responses)
                    st.success(f"Saved candidate with score {score:.1f}")
                    if summary:
                        st.markdown(f"**Summary:** {summary}")
                    if matches:
                        st.markdown(f"**Highlights:** {', '.join(matches)}")

            st.markdown("---")
            st.subheader("Candidate Dashboard")
            candidates = list_candidates()
            total = len(candidates)
            average_score = sum(item["score"] for item in candidates) / total if total else 0.0
            latest = candidates[0]["created_at"] if candidates else "—"

            stats_cols = st.columns(3)
            stats_cols[0].metric("Total Candidates", total)
            stats_cols[1].metric("Average Score", f"{average_score:.1f}")
            stats_cols[2].metric("Latest Submission", latest)

            for item in candidates:
                st.markdown(
                    f"**{item.get('name', 'No name')}** — {item.get('email', 'No email')}"
                )
                st.markdown(
                    f"Score: `{item.get('score', 0):.1f}` · Submitted: {item.get('created_at', '—')}"
                )
                st.info(item.get('summary', 'No summary available.'))

        with right:
            st.subheader("Assistant Chat")
            if not config["chat_enabled"]:
                st.warning(
                    "Chat is disabled because OPENAI_API_KEY is not configured. Set the key to enable the assistant."
                )
                st.text_input("Ask a question", value="", disabled=True)
                st.button("Send", disabled=True)
            else:
                if "chat_history" not in st.session_state:
                    st.session_state["chat_history"] = []
                user_input = st.text_input("Ask a question", key="chat_input")
                if st.button("Send") and user_input:
                    st.session_state["chat_history"].append(("You", user_input))
                    answer = chat_with_assistant(user_input)
                    st.session_state["chat_history"].append(("Assistant", answer))

                for role, message in st.session_state.get("chat_history", []):
                    if role == "You":
                        st.markdown(f"**{role}:** {message}")
                    else:
                        st.markdown(f"**{role}:** {message}")

    else:
        st.markdown("# Admin Dashboard")
        st.markdown("Enter admin credentials to view candidate reports and download submissions.")
        username = st.text_input("Username", key="admin_user")
        password = st.text_input("Password", type="password", key="admin_pass")
        if st.button("Log in"):
            if username == config["admin_user"] and password == config["admin_pass"]:
                st.session_state["admin_authenticated"] = True
            else:
                st.session_state["admin_authenticated"] = False
                st.error("Invalid admin credentials.")

        if st.session_state.get("admin_authenticated"):
            candidates = list_candidates()
            total = len(candidates)
            average_score = sum(item["score"] for item in candidates) / total if total else 0.0
            pass_rate = (
                f"{int(sum(1 for item in candidates if item["score"] >= 6) / total * 100)}%"
                if total
                else "0%"
            )
            st.metric("Candidates", total)
            st.metric("Average Score", f"{average_score:.1f}")
            st.metric("Pass Rate", pass_rate)

            csv_data = candidate_csv(candidates)
            st.download_button("Download CSV", data=csv_data, file_name="candidates.csv", mime="text/csv")

            st.markdown("---")
            for item in candidates:
                st.markdown(
                    f"**{item.get('name', 'No name')}** — {item.get('email', 'No email')} | Score: {item.get('score', 0):.1f}"
                )
                st.write(item.get('summary', 'No summary available.'))
                st.write(f"Submitted: {item.get('created_at', '—')}")
                st.markdown("---")


if __name__ == "__main__":
    main()

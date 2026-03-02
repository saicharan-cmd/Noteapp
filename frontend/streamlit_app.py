import os
import requests
import streamlit as st

API_BASE = os.getenv("API_BASE_URL", "http://backend:8000")

st.set_page_config(page_title="Notes App", page_icon=":memo:", layout="wide")

if "theme_mode" not in st.session_state:
    st.session_state["theme_mode"] = "Light"


def inject_theme(mode: str) -> None:
    if mode == "Dark":
        bg_style = """
            radial-gradient(circle at 12% 12%, #1f3043 0, transparent 35%),
            radial-gradient(circle at 88% 20%, #332a3a 0, transparent 30%),
            linear-gradient(165deg, #101922 0%, #151a2b 100%)
        """
        palette = {
            "title": "#e4f2f8",
            "sub": "#afc8d6",
            "note": "#f2f8fb",
            "meta": "#9db8c8",
            "chip_bg": "#2a4a5a",
            "chip_text": "#d7eef7",
            "btn_bg": "#2f7ea4",
            "btn_text": "#f5fbff",
            "btn_border": "#569dbf",
            "body_text": "#dbeaf2",
            "muted_text": "#a9c1cf",
            "input_bg": "#1a2a37",
            "input_text": "#e9f4fa",
            "input_border": "#3f6072",
            "card_bg": "rgba(20, 35, 48, 0.84)",
            "sidebar_bg": "rgba(16, 27, 38, 0.95)",
        }
    else:
        bg_style = """
            radial-gradient(circle at 10% 10%, #e8f7ff 0, transparent 35%),
            radial-gradient(circle at 90% 20%, #fff3df 0, transparent 30%),
            linear-gradient(160deg, #f5fafc 0%, #eef6f7 100%)
        """
        palette = {
            "title": "#143642",
            "sub": "#3d5a66",
            "note": "#0f2f3a",
            "meta": "#4a6570",
            "chip_bg": "#d8edf0",
            "chip_text": "#0f3f49",
            "btn_bg": "#0f6d8c",
            "btn_text": "#ffffff",
            "btn_border": "#0f6d8c",
            "body_text": "#102a33",
            "muted_text": "#2f4a56",
            "input_bg": "#ffffff",
            "input_text": "#102a33",
            "input_border": "#9fc0cc",
            "card_bg": "rgba(255,255,255,0.78)",
            "sidebar_bg": "rgba(247, 252, 255, 0.96)",
        }

    st.markdown(
        f"""
        <style>
        .stApp {{
            background: {bg_style};
            font-family: "Poppins", "Segoe UI", sans-serif;
        }}
        .stApp, .stApp p, .stApp label, .stApp li, .stApp span, .stMarkdown, .stText {{
            color: {palette.get("body_text", palette["note"])} !important;
        }}
        .stCaption, .stApp small {{
            color: {palette.get("muted_text", palette["meta"])} !important;
        }}
        [data-testid="stMetricValue"], [data-testid="stMetricLabel"] {{
            color: {palette.get("body_text", palette["note"])} !important;
        }}
        [data-baseweb="tab-list"] button {{
            color: {palette.get("body_text", palette["note"])} !important;
        }}
        [data-baseweb="input"] input,
        [data-baseweb="textarea"] textarea {{
            color: {palette.get("input_text", palette["note"])} !important;
            background-color: {palette.get("input_bg", "#ffffff")} !important;
        }}
        [data-baseweb="input"],
        [data-baseweb="textarea"] {{
            border-color: {palette.get("input_border", palette["btn_border"])} !important;
        }}
        [data-testid="stSidebar"] {{
            background: {palette.get("sidebar_bg", palette.get("card_bg", "transparent"))} !important;
            border-right: 1px solid {palette.get("input_border", palette["btn_border"])} !important;
        }}
        [data-testid="stSidebar"] * {{
            color: {palette.get("body_text", palette["note"])} !important;
        }}
        [data-testid="stSidebar"] [data-baseweb="input"] input {{
            color: {palette.get("input_text", palette["note"])} !important;
            background-color: {palette.get("input_bg", "#ffffff")} !important;
        }}
        [data-testid="stSidebar"] [data-baseweb="textarea"] textarea {{
            color: {palette.get("input_text", palette["note"])} !important;
            background-color: {palette.get("input_bg", "#ffffff")} !important;
        }}
        [data-testid="stVerticalBlockBorderWrapper"] {{
            background: {palette.get("card_bg", "transparent")} !important;
            border-radius: 12px;
        }}
        .app-title {{
            font-size: 2.2rem;
            font-weight: 700;
            color: {palette["title"]};
            margin-bottom: 0.15rem;
        }}
        .app-sub {{
            color: {palette["sub"]};
            margin-bottom: 1rem;
        }}
        .note-header {{
            font-size: 1.2rem;
            font-weight: 700;
            color: {palette["note"]};
        }}
        .note-meta {{
            color: {palette["meta"]};
            font-size: 0.82rem;
            margin-top: 0.2rem;
        }}
        .tag-chip {{
            display: inline-block;
            background: {palette["chip_bg"]};
            color: {palette["chip_text"]};
            border-radius: 12px;
            padding: 2px 8px;
            margin-right: 6px;
            margin-top: 4px;
            font-size: 0.78rem;
            font-weight: 600;
        }}
        .stButton > button, .stFormSubmitButton > button {{
            background-color: {palette["btn_bg"]} !important;
            color: {palette["btn_text"]} !important;
            border: 1px solid {palette["btn_border"]} !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
            box-shadow: 0 6px 16px rgba(0, 0, 0, 0.12) !important;
        }}
        .stButton > button:hover, .stFormSubmitButton > button:hover {{
            filter: brightness(1.08);
            transform: translateY(-1px);
        }}
        [data-baseweb="tab"] {{
            border-radius: 10px !important;
            font-weight: 600 !important;
        }}
        [data-baseweb="tab"][aria-selected="true"] {{
            background: {palette.get("chip_bg", "#d8edf0")} !important;
        }}
        .icon-chip {{
            display: inline-block;
            padding: 5px 10px;
            margin-right: 8px;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 600;
            background: {palette.get("chip_bg", "#d8edf0")};
            color: {palette.get("chip_text", "#0f3f49")};
        }}
        .hero-banner {{
            padding: 10px 14px;
            border-radius: 12px;
            margin-bottom: 8px;
            background: {palette.get("card_bg", "rgba(255,255,255,0.78)")};
            border: 1px solid {palette.get("input_border", palette["btn_border"])};
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )

st.markdown('<div class="app-title">📝 Note App</div>', unsafe_allow_html=True)
st.markdown('<div class="app-sub">FastAPI + MongoDB + Streamlit</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-banner"><span class="icon-chip">🔎 Search</span><span class="icon-chip">📌 Pin</span><span class="icon-chip">🏷 Tags</span><span class="icon-chip">🆔 Custom ID</span></div>',
    unsafe_allow_html=True,
)


def api_create_note_auto_id(title: str, content: str, tags: list[str], pinned: bool):
    payload = {"title": title, "content": content, "tags": tags, "pinned": pinned}
    return requests.post(f"{API_BASE}/notes", json=payload, timeout=10)


def api_create_note_with_id(note_id: str, title: str, content: str, tags: list[str], pinned: bool):
    payload = {"id": note_id, "title": title, "content": content, "tags": tags, "pinned": pinned}
    return requests.post(f"{API_BASE}/notes", json=payload, timeout=10)


def api_list_notes(search: str = "", pinned: bool | None = None, tag: str = ""):
    params = {}
    if search.strip():
        params["search"] = search.strip()
    if pinned is not None:
        params["pinned"] = str(pinned).lower()
    if tag.strip():
        params["tag"] = tag.strip()
    return requests.get(f"{API_BASE}/notes", params=params, timeout=10)


def api_stats():
    return requests.get(f"{API_BASE}/notes/stats", timeout=10)


def api_get_note(note_id: str):
    return requests.get(f"{API_BASE}/notes/{note_id}", timeout=10)


def api_update_note(note_id: str, title: str, content: str, tags: list[str], pinned: bool):
    payload = {"title": title, "content": content, "tags": tags, "pinned": pinned}
    return requests.put(f"{API_BASE}/notes/{note_id}", json=payload, timeout=10)


def api_delete_note(note_id: str):
    return requests.delete(f"{API_BASE}/notes/{note_id}", timeout=10)


def parse_tags(text: str) -> list[str]:
    return [item.strip() for item in text.split(",") if item.strip()]


with st.sidebar:
    theme_mode = st.radio("Theme", ["Light", "Dark"], index=0 if st.session_state["theme_mode"] == "Light" else 1)
    st.session_state["theme_mode"] = theme_mode
    st.divider()
    st.header("🎛 Filters")
    search_query = st.text_input("🔎 Search title/content")
    tag_query = st.text_input("🏷 Tag")
    pinned_only = st.toggle("📌 Pinned only", value=False)
    st.caption("Tip: tags are comma-separated while creating/updating notes.")

inject_theme(st.session_state["theme_mode"])

stats_col1, stats_col2, stats_col3 = st.columns(3)
try:
    stats_res = api_stats()
    if stats_res.status_code == 200:
        stats_data = stats_res.json()
    else:
        stats_data = {"total": 0, "pinned": 0}
except requests.RequestException:
    stats_data = {"total": 0, "pinned": 0}

stats_col1.metric("🗂 Total Notes", stats_data.get("total", 0))
stats_col2.metric("📌 Pinned", stats_data.get("pinned", 0))
stats_col3.metric("📄 Unpinned", max(stats_data.get("total", 0) - stats_data.get("pinned", 0), 0))

tab_create, tab_find = st.tabs(["➕ Create", "🔍 Find by ID"])

with tab_create:
    with st.form("create_note_form"):
        custom_id = st.text_input("Custom ID (optional)")
        new_title = st.text_input("🧾 Title")
        new_content = st.text_area("✍ Content", height=140)
        new_tags = st.text_input("🏷 Tags (comma separated)")
        new_pinned = st.toggle("📌 Pin note", value=False)
        create_submit = st.form_submit_button("💾 Save Note")

        if create_submit:
            if not new_title.strip() or not new_content.strip():
                st.error("Title and content are required.")
            else:
                tags = parse_tags(new_tags)
                try:
                    if custom_id.strip():
                        response = api_create_note_with_id(
                            custom_id.strip(),
                            new_title.strip(),
                            new_content.strip(),
                            tags,
                            new_pinned,
                        )
                    else:
                        response = api_create_note_auto_id(
                            new_title.strip(),
                            new_content.strip(),
                            tags,
                            new_pinned,
                        )
                    if response.status_code == 201:
                        st.success("Note created.")
                        st.rerun()
                    else:
                        st.error(f"Create failed: {response.text}")
                except requests.RequestException as exc:
                    st.error(f"API error: {exc}")

with tab_find:
    with st.form("find_note_form"):
        find_id = st.text_input("🆔 Enter note ID")
        find_submit = st.form_submit_button("🔎 Find")
    if find_submit:
        if not find_id.strip():
            st.error("Please enter an ID.")
        else:
            try:
                find_response = api_get_note(find_id.strip())
                if find_response.status_code == 200:
                    found = find_response.json()
                    st.success("Note found.")
                    st.markdown(f"### {found['title']}")
                    st.write(found["content"])
                    st.caption(f"ID: {found['id']}")
                elif find_response.status_code == 404:
                    st.warning("Note not found.")
                else:
                    st.error(f"Find failed: {find_response.text}")
            except requests.RequestException as exc:
                st.error(f"API error: {exc}")

st.subheader("📚 Notes")

try:
    pinned_filter = True if pinned_only else None
    notes_response = api_list_notes(search=search_query, pinned=pinned_filter, tag=tag_query)
    if notes_response.status_code != 200:
        st.error(f"Could not fetch notes: {notes_response.text}")
        st.stop()
    notes = notes_response.json()
except requests.RequestException as exc:
    st.error(f"API error: {exc}")
    st.stop()

if not notes:
    st.info("No notes matched your current filters.")

for note in notes:
    with st.container(border=True):
        title_text = note["title"]
        if note.get("pinned"):
            title_text = f"📌 {title_text}"
        else:
            title_text = f"📄 {title_text}"
        st.markdown(f'<div class="note-header">{title_text}</div>', unsafe_allow_html=True)
        st.write(note["content"])
        tags = note.get("tags", [])
        if tags:
            tags_html = "".join([f'<span class="tag-chip">#{t}</span>' for t in tags])
            st.markdown(tags_html, unsafe_allow_html=True)
        st.markdown(
            (
                f'<div class="note-meta">ID: {note["id"]} | '
                f'Updated: {note.get("updated_at", "-")} | '
                f'Created: {note.get("created_at", "-")}</div>'
            ),
            unsafe_allow_html=True,
        )

        with st.expander("✏ Edit"):
            with st.form(f"update_form_{note['id']}"):
                edit_title = st.text_input("🧾 Edit title", value=note["title"], key=f"title_{note['id']}")
                edit_content = st.text_area(
                    "✍ Edit content",
                    value=note["content"],
                    key=f"content_{note['id']}",
                    height=120,
                )
                edit_tags = st.text_input(
                    "🏷 Edit tags (comma separated)",
                    value=",".join(note.get("tags", [])),
                    key=f"tags_{note['id']}",
                )
                edit_pinned = st.toggle("📌 Pinned", value=note.get("pinned", False), key=f"pin_{note['id']}")
                update_submit = st.form_submit_button("✅ Update")

                if update_submit:
                    if not edit_title.strip() or not edit_content.strip():
                        st.error("Title and content are required.")
                    else:
                        try:
                            update_response = api_update_note(
                                note["id"],
                                edit_title.strip(),
                                edit_content.strip(),
                                parse_tags(edit_tags),
                                edit_pinned,
                            )
                            if update_response.status_code == 200:
                                st.success("Updated.")
                                st.rerun()
                            else:
                                st.error(f"Update failed: {update_response.text}")
                        except requests.RequestException as exc:
                            st.error(f"API error: {exc}")

        if st.button("🗑 Delete", key=f"delete_{note['id']}"):
            try:
                delete_response = api_delete_note(note["id"])
                if delete_response.status_code == 204:
                    st.success("Deleted.")
                    st.rerun()
                else:
                    st.error(f"Delete failed: {delete_response.text}")
            except requests.RequestException as exc:
                st.error(f"API error: {exc}")

import os
import requests
import streamlit as st

API_BASE = os.getenv("API_BASE_URL", "http://backend:8000")

st.set_page_config(page_title="Notes App", page_icon=":memo:", layout="wide")
st.title("Notes App")
st.caption("FastAPI + MongoDB + Streamlit")


def api_create_note(title: str, content: str):
    return requests.post(f"{API_BASE}/notes", json={"title": title, "content": content}, timeout=10)


def api_create_note_with_id(note_id: str, title: str, content: str):
    return requests.post(
        f"{API_BASE}/notes",
        json={"id": note_id, "title": title, "content": content},
        timeout=10,
    )


def api_list_notes():
    return requests.get(f"{API_BASE}/notes", timeout=10)


def api_get_note(note_id: str):
    return requests.get(f"{API_BASE}/notes/{note_id}", timeout=10)


def api_update_note(note_id: str, title: str, content: str):
    payload = {"title": title, "content": content}
    return requests.put(f"{API_BASE}/notes/{note_id}", json=payload, timeout=10)


def api_delete_note(note_id: str):
    return requests.delete(f"{API_BASE}/notes/{note_id}", timeout=10)


with st.expander("Create Note", expanded=True):
    with st.form("create_note_form"):
        custom_id = st.text_input("Custom ID (optional)")
        new_title = st.text_input("Title")
        new_content = st.text_area("Content")
        create_submit = st.form_submit_button("Create")

        if create_submit:
            if not new_title.strip() or not new_content.strip():
                st.error("Title and content are required.")
            else:
                try:
                    clean_id = custom_id.strip()
                    if clean_id:
                        response = api_create_note_with_id(clean_id, new_title.strip(), new_content.strip())
                    else:
                        response = api_create_note(new_title.strip(), new_content.strip())
                    if response.status_code == 201:
                        st.success("Note created.")
                        st.rerun()
                    else:
                        st.error(f"Create failed: {response.text}")
                except requests.RequestException as exc:
                    st.error(f"API error: {exc}")

st.subheader("Find Note By ID")
with st.form("find_note_form"):
    find_id = st.text_input("Enter note ID")
    find_submit = st.form_submit_button("Find")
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

st.subheader("All Notes")

try:
    notes_response = api_list_notes()
    if notes_response.status_code != 200:
        st.error(f"Could not fetch notes: {notes_response.text}")
        st.stop()
    notes = notes_response.json()
except requests.RequestException as exc:
    st.error(f"API error: {exc}")
    st.stop()

if not notes:
    st.info("No notes yet.")

for note in notes:
    with st.container(border=True):
        st.markdown(f"### {note['title']}")
        st.write(note["content"])
        st.caption(f"ID: {note['id']}")

        col1, col2 = st.columns(2)

        with col1:
            with st.form(f"update_form_{note['id']}"):
                edit_title = st.text_input("Edit title", value=note["title"], key=f"title_{note['id']}")
                edit_content = st.text_area("Edit content", value=note["content"], key=f"content_{note['id']}")
                update_submit = st.form_submit_button("Update")
                if update_submit:
                    if not edit_title.strip() or not edit_content.strip():
                        st.error("Title and content are required.")
                    else:
                        try:
                            update_response = api_update_note(note["id"], edit_title.strip(), edit_content.strip())
                            if update_response.status_code == 200:
                                st.success("Updated.")
                                st.rerun()
                            else:
                                st.error(f"Update failed: {update_response.text}")
                        except requests.RequestException as exc:
                            st.error(f"API error: {exc}")

        with col2:
            if st.button("Delete", key=f"delete_{note['id']}"):
                try:
                    delete_response = api_delete_note(note["id"])
                    if delete_response.status_code == 204:
                        st.success("Deleted.")
                        st.rerun()
                    else:
                        st.error(f"Delete failed: {delete_response.text}")
                except requests.RequestException as exc:
                    st.error(f"API error: {exc}")

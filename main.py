import streamlit as st
import json
import os
from uuid import uuid4

LIBRARY_FILE = "library.json"

# ---------- Theme / Background ----------
st.set_page_config(page_title="Personal Library Manager", page_icon="📚", layout="centered")
st.markdown(
    """
    <style>
    .stApp {
        background-image:
            linear-gradient(rgba(8,8,12,0.55), rgba(8,8,12,0.75)),
            url('https://images.unsplash.com/photo-1519681393784-d120267933ba?q=80&w=1600&auto=format&fit=crop');
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }
    .block-container {
        padding: 2.5rem 1.5rem 4rem 1.5rem;
        color: #ffffff;
    }
    .glass {
        background: rgba(255,255,255,0.06);
        border: 1px solid rgba(255,255,255,0.14);
        border-radius: 14px;
        padding: 1rem 1.2rem;
        backdrop-filter: blur(8px);
    }
    .muted { color: #cfd3dc; font-size: 0.9rem; }
    .chip {
        display:inline-block; padding:.1rem .55rem; margin:.15rem;
        border:1px solid rgba(255,255,255,0.25); border-radius:999px; font-size:.75rem;
        color:#e8ecf3;
    }
    .divider { height:1px; background:rgba(255,255,255,0.16); margin:.6rem 0 1rem; }
    </style>
    """,
    unsafe_allow_html=True
)

# ---------- Storage ----------
def load_library():
    if os.path.exists(LIBRARY_FILE):
        try:
            with open(LIBRARY_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            # ensure ids for older data
            out = []
            for b in data:
                if "id" not in b:
                    b["id"] = str(uuid4())[:8]
                out.append(b)
            return out
        except Exception:
            return []
    return []

def save_library(library):
    with open(LIBRARY_FILE, "w", encoding="utf-8") as f:
        json.dump(library, f, indent=4, ensure_ascii=False)

if "library" not in st.session_state:
    st.session_state.library = load_library()

library = st.session_state.library

# ---------- Sidebar ----------
st.sidebar.title("📚 Library Menu")
menu = st.sidebar.radio(
    "Go to",
    ["🏠 Home", "➕ Add Book", "📖 View Library", "🔍 Search Book", "✏️ Edit / Toggle Read", "❌ Remove Book", "📊 Stats", "⬇️ Export / ⬆️ Import"],
)

st.sidebar.markdown("<div class='muted'>Data file: <code>library.json</code></div>", unsafe_allow_html=True)

# ---------- Header ----------
st.title("📚 Personal Library Manager")
st.caption("Minimal, fast, and local — your books, your way.")

# ---------- Pages ----------
if menu == "🏠 Home":
    st.markdown("""
    <div class="glass">
        <h3>👋 Welcome!</h3>
        <div class='divider'></div>
        <p>Manage your personal collection: add, search, mark as read, and export/import your data.</p>
        <p class='muted'>Tip: Use the <b>Search</b> page to quickly filter by title or author.</p>
    </div>
    """, unsafe_allow_html=True)

elif menu == "➕ Add Book":
    st.subheader("➕ Add a New Book")
    with st.form("add_form", clear_on_submit=True):
        title = st.text_input("📘 Book Title *")
        author = st.text_input("✍️ Author *")
        year = st.number_input("📅 Publication Year", min_value=0, step=1, format="%d")
        genre = st.text_input("🎭 Genre")
        read_state = st.selectbox("📖 Have you read it?", ["No", "Yes"])
        submitted = st.form_submit_button("Add Book")
        if submitted:
            if not title.strip() or not author.strip():
                st.error("Title and Author are required.")
            else:
                book = {
                    "id": str(uuid4())[:8],
                    "title": title.strip(),
                    "author": author.strip(),
                    "year": int(year) if year else 0,
                    "genre": genre.strip(),
                    "read": True if read_state == "Yes" else False,
                }
                library.append(book)
                save_library(library)
                st.success(f"✅ '{book['title']}' added!")

elif menu == "📖 View Library":
    st.subheader("📚 Your Books")
    if not library:
        st.info("No books yet. Add some from the 'Add Book' tab.")
    else:
        for idx, b in enumerate(library, start=1):
            status = "✅ Read" if b.get("read") else "📌 Unread"
            with st.container():
                st.markdown(
                    f"""
                    <div class="glass">
                        <div><b>{idx}. {b.get('title','')}</b> <span class="muted">— {b.get('author','')}</span></div>
                        <div class="muted">Year: {b.get('year') or '—'} • Genre: {b.get('genre') or '—'} • {status}</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

elif menu == "🔍 Search Book":
    st.subheader("🔍 Search Your Books")
    search_by = st.radio("Search by", ["Title", "Author"], horizontal=True)
    query = st.text_input("🔎 Enter search text")
    if query.strip():
        key = search_by.lower()
        results = [b for b in library if query.lower() in str(b.get(key,"")).lower()]
        if results:
            st.success(f"📚 Found {len(results)} matching book(s):")
            for b in results:
                status = "✅ Read" if b.get("read") else "📌 Unread"
                st.markdown(f"- **{b['title']}** by *{b['author']}* ({b.get('year') or '—'}) — {b.get('genre') or '—'} — {status}")
        else:
            st.warning("No matching books found.")

elif menu == "✏️ Edit / Toggle Read":
    st.subheader("✏️ Edit a Book or Toggle Read Status")
    if not library:
        st.info("No books to edit.")
    else:
        ids = [f"{b['id']} — {b['title']} ({b['author']})" for b in library]
        choice = st.selectbox("Select a book", ids)
        sel = library[ids.index(choice)]
        with st.form("edit_form"):
            e_title = st.text_input("Title", value=sel["title"])
            e_author = st.text_input("Author", value=sel["author"])
            e_year = st.number_input("Year", min_value=0, step=1, value=int(sel.get("year") or 0), format="%d")
            e_genre = st.text_input("Genre", value=sel.get("genre",""))
            e_read = st.checkbox("Read", value=bool(sel.get("read")))
            c1, c2 = st.columns(2)
            save_btn = c1.form_submit_button("💾 Save Changes")
            if save_btn:
                if not e_title.strip() or not e_author.strip():
                    st.error("Title and Author are required.")
                else:
                    sel["title"] = e_title.strip()
                    sel["author"] = e_author.strip()
                    sel["year"] = int(e_year) if e_year else 0
                    sel["genre"] = e_genre.strip()
                    sel["read"] = bool(e_read)
                    save_library(library)
                    st.success("Changes saved.")

elif menu == "❌ Remove Book":
    st.subheader("🗑️ Remove a Book")
    if not library:
        st.info("No books to remove.")
    else:
        names = [f"{b['title']} — {b['author']} ({b['id']})" for b in library]
        choice = st.selectbox("Choose book to remove", names)
        if st.button("Remove", type="primary"):
            idx = names.index(choice)
            removed = library.pop(idx)
            save_library(library)
            st.success(f"🗑️ Removed '{removed['title']}'")

elif menu == "📊 Stats":
    st.subheader("📊 Library Stats")
    total = len(library)
    read_count = sum(1 for b in library if b.get("read"))
    unread = total - read_count
    if total == 0:
        st.info("Add books to see stats.")
    else:
        percent = round((read_count / total) * 100)
        c1, c2, c3 = st.columns(3)
        c1.metric("Total", total)
        c2.metric("Read", read_count)
        c3.metric("Unread", unread)
        st.progress(int(percent))
        st.write(f"📈 **Read Percentage:** {percent}%")
        with st.expander("Danger Zone"):
            if st.button("Clear All Books"):
                library.clear()
                save_library(library)
                st.warning("All books cleared. (File overwritten)")

elif menu == "⬇️ Export / ⬆️ Import":
    st.subheader("⬇️ Export / ⬆️ Import")
    st.markdown("<div class='muted'>Backup or move your library between devices.</div>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)

    with col1:
        if st.button("Download library.json"):
            data = json.dumps(library, indent=2, ensure_ascii=False)
            st.download_button("Save file", data=data, file_name="library.json", mime="application/json")

    with col2:
        file = st.file_uploader("Upload library.json", type=["json"])
        if file and st.button("Import"):
            try:
                data = json.load(file)
                # normalize/import
                new_list = []
                for b in data:
                    new_list.append({
                        "id": b.get("id", str(uuid4())[:8]),
                        "title": b.get("title","").strip(),
                        "author": b.get("author","").strip(),
                        "year": int(b.get("year") or 0),
                        "genre": b.get("genre","").strip(),
                        "read": bool(b.get("read", False))
                    })
                st.session_state.library = new_list
                save_library(new_list)
                st.success("Imported successfully.")
            except Exception as e:
                st.error(f"Import failed: {e}")

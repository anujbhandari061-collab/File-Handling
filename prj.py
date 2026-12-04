import shutil
from datetime import datetime
from pathlib import Path
 
import streamlit as st
 
# ---------- setup ----------
st.set_page_config(page_title="Filebox", page_icon="🗂️", layout="wide")
 
ROOT = Path("workspace")
ROOT.mkdir(exist_ok=True)
 
# Palette
INK = "#16303F"       # deep blue-green, sidebar and headings
SLATE = "#5A6F7D"     # secondary text
MIST = "#ECF0F2"      # page background
LINE = "#D3DCE1"      # borders
FOLDER = "#E2A52B"    # folder yellow, the single accent
BRICK = "#B2443A"     # destructive actions
 
st.markdown(
    f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700&display=swap');
 
html, body, [class*="css"], .stApp {{ font-family: 'Figtree', sans-serif; }}
.stApp {{ background: {MIST}; color: {INK}; }}
#MainMenu, footer, header {{ visibility: hidden; }}
.block-container {{ padding-top: 2.2rem; max-width: 1100px; }}
 
h1, h2, h3 {{ color: {INK}; letter-spacing: -0.01em; font-weight: 700; }}
h1 {{ font-size: 2rem; margin-bottom: 0.2rem; }}
.sub {{ color: {SLATE}; margin-bottom: 1.6rem; }}
 
/* sidebar */
section[data-testid="stSidebar"] {{ background: {INK}; }}
section[data-testid="stSidebar"] * {{ color: #DCE6EB; }}
section[data-testid="stSidebar"] .brand {{
    font-size: 1.5rem; font-weight: 700; color: #fff; margin: 0.4rem 0 0.1rem 0;
}}
section[data-testid="stSidebar"] .brand span {{ color: {FOLDER}; }}
section[data-testid="stSidebar"] .path {{
    font-size: 0.8rem; color: #8FA6B3; margin-bottom: 1.6rem;
}}
section[data-testid="stSidebar"] label p {{ font-size: 1rem; }}
 
/* stat blocks */
.stat {{
    background: #fff; border: 1px solid {LINE}; border-left: 4px solid {FOLDER};
    border-radius: 6px; padding: 0.9rem 1.1rem;
}}
.stat b {{ font-size: 1.6rem; color: {INK}; display: block; line-height: 1.2; }}
.stat small {{ color: {SLATE}; font-size: 0.85rem; }}
 
/* tabs */
button[data-baseweb="tab"] {{ font-weight: 600; color: {SLATE}; }}
button[data-baseweb="tab"][aria-selected="true"] {{ color: {INK}; }}
div[data-baseweb="tab-highlight"] {{ background-color: {FOLDER}; }}
 
/* inputs */
div[data-baseweb="input"], div[data-baseweb="select"] > div, textarea {{
    background: #fff !important; border-radius: 6px !important;
}}
div[data-testid="stForm"] {{
    background: #fff; border: 1px solid {LINE}; border-radius: 8px; padding: 1.2rem;
}}
 
/* buttons */
.stButton > button, .stFormSubmitButton > button, .stDownloadButton > button {{
    background: {INK}; color: #fff; border: none; border-radius: 6px;
    font-weight: 600; padding: 0.5rem 1.3rem;
}}
.stButton > button:hover, .stFormSubmitButton > button:hover {{
    background: #23455A; color: #fff;
}}
.danger .stButton > button, .danger .stFormSubmitButton > button {{ background: {BRICK}; }}
.danger .stButton > button:hover, .danger .stFormSubmitButton > button:hover {{ background: #963A31; }}
 
/* table */
div[data-testid="stDataFrame"] {{ border: 1px solid {LINE}; border-radius: 8px; overflow: hidden; }}
</style>
""",
    unsafe_allow_html=True,
)
 
 
# ---------- helpers ----------
def resolve(rel: str) -> Path:
    """Turn a user-given name into a path that must stay inside ROOT."""
    p = (ROOT / rel).resolve()
    root = ROOT.resolve()
    if p != root and root not in p.parents:
        raise ValueError("That path is outside the workspace.")
    return p
 
 
def rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()
 
 
def folders() -> list[str]:
    return [rel(p) for p in sorted(ROOT.rglob("*")) if p.is_dir()]
 
 
def files() -> list[str]:
    return [rel(p) for p in sorted(ROOT.rglob("*")) if p.is_file()]
 
 
def human(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"
 
 
def notify(kind: str, msg: str):
    st.session_state["flash"] = (kind, msg)
    st.rerun()
 
 
def show_flash():
    if "flash" in st.session_state:
        kind, msg = st.session_state.pop("flash")
        getattr(st, kind)(msg)
 
 
def header(title: str, sub: str):
    st.markdown(f"<h1>{title}</h1><div class='sub'>{sub}</div>", unsafe_allow_html=True)
    show_flash()
 
 
# ---------- sidebar ----------
with st.sidebar:
    st.markdown("<div class='brand'>File<span>box</span></div>", unsafe_allow_html=True)
    st.markdown(f"<div class='path'>{ROOT.resolve()}</div>", unsafe_allow_html=True)
    page = st.radio("Go to", ["Overview", "Folders", "Files"], label_visibility="collapsed")
 
 
# ---------- overview ----------
if page == "Overview":
    header("Overview", "Everything inside your workspace.")
 
    all_files = [p for p in ROOT.rglob("*") if p.is_file()]
    total = sum(p.stat().st_size for p in all_files)
 
    c1, c2, c3 = st.columns(3)
    for col, value, label in (
        (c1, len(folders()), "folders"),
        (c2, len(all_files), "files"),
        (c3, human(total), "total size"),
    ):
        col.markdown(f"<div class='stat'><b>{value}</b><small>{label}</small></div>", unsafe_allow_html=True)
 
    st.write("")
    rows = []
    for p in sorted(ROOT.rglob("*")):
        s = p.stat()
        rows.append(
            {
                "Name": rel(p),
                "Type": "Folder" if p.is_dir() else "File",
                "Size": "" if p.is_dir() else human(s.st_size),
                "Modified": datetime.fromtimestamp(s.st_mtime).strftime("%d %b %Y, %H:%M"),
            }
        )
    if rows:
        st.dataframe(rows, use_container_width=True, hide_index=True)
    else:
        st.info("The workspace is empty. Create a folder or a file to get started.")
 
 
# ---------- folders ----------
elif page == "Folders":
    header("Folders", "Create, rename and remove folders.")
    t_new, t_rename, t_delete = st.tabs(["Create", "Rename", "Delete"])
 
    with t_new:
        with st.form("new_folder", clear_on_submit=True):
            name = st.text_input("Folder name", placeholder="e.g. reports/2026")
            submitted = st.form_submit_button("Create folder")
        if submitted:
            try:
                if not name.strip():
                    st.error("Enter a folder name.")
                else:
                    p = resolve(name.strip())
                    if p.exists():
                        st.error(f"'{name}' already exists. Pick a different name.")
                    else:
                        p.mkdir(parents=True)
                        notify("success", f"Created folder '{name}'.")
            except ValueError as e:
                st.error(str(e))
 
    with t_rename:
        options = folders()
        if not options:
            st.info("No folders to rename yet.")
        else:
            with st.form("rename_folder", clear_on_submit=True):
                old = st.selectbox("Folder", options)
                new = st.text_input("New name")
                submitted = st.form_submit_button("Rename folder")
            if submitted:
                try:
                    if not new.strip():
                        st.error("Enter a new name.")
                    else:
                        target = resolve(new.strip())
                        if target.exists():
                            st.error(f"'{new}' already exists.")
                        else:
                            resolve(old).rename(target)
                            notify("success", f"Renamed '{old}' to '{new}'.")
                except (ValueError, OSError) as e:
                    st.error(str(e))
 
    with t_delete:
        options = folders()
        if not options:
            st.info("No folders to delete.")
        else:
            target = st.selectbox("Folder", options, key="del_folder")
            p = resolve(target)
            count = sum(1 for _ in p.rglob("*"))
            if count:
                st.warning(f"'{target}' contains {count} item(s). Deleting it removes all of them.")
                ok = st.checkbox("Delete the folder and everything inside it")
            else:
                ok = True
            st.markdown("<div class='danger'>", unsafe_allow_html=True)
            clicked = st.button("Delete folder", disabled=not ok)
            st.markdown("</div>", unsafe_allow_html=True)
            if clicked:
                try:
                    shutil.rmtree(p) if count else p.rmdir()
                    notify("success", f"Deleted folder '{target}'.")
                except PermissionError:
                    st.error("Permission denied. Close any program using this folder and try again.")
                except OSError as e:
                    st.error(f"Could not delete the folder: {e}")
 
 
# ---------- files ----------
else:
    header("Files", "Write, read, edit and remove files.")
    t_new, t_open, t_edit, t_rename, t_delete = st.tabs(
        ["Create", "Open", "Edit", "Rename", "Delete"]
    )
 
    with t_new:
        with st.form("new_file", clear_on_submit=True):
            c1, c2 = st.columns([1, 2])
            where = c1.selectbox("Save in", ["(workspace root)"] + folders())
            name = c2.text_input("File name", placeholder="notes.txt")
            content = st.text_area("Content", height=180)
            submitted = st.form_submit_button("Create file")
        if submitted:
            try:
                if not name.strip():
                    st.error("Enter a file name with an extension.")
                else:
                    path = name.strip() if where.startswith("(") else f"{where}/{name.strip()}"
                    p = resolve(path)
                    if p.exists():
                        st.error(f"'{path}' already exists. Pick a different name.")
                    else:
                        p.write_text(content, encoding="utf-8")
                        notify("success", f"Created '{path}'.")
            except (ValueError, OSError) as e:
                st.error(str(e))
 
    all_files = files()
 
    with t_open:
        if not all_files:
            st.info("No files yet.")
        else:
            sel = st.selectbox("File", all_files, key="open_sel")
            p = resolve(sel)
            try:
                text = p.read_text(encoding="utf-8")
                st.code(text if text else "(empty file)", language=None)
            except UnicodeDecodeError:
                st.warning("This file isn't plain text, so it can't be previewed.")
            st.download_button("Download", p.read_bytes(), file_name=p.name)
 
    with t_edit:
        if not all_files:
            st.info("No files yet.")
        else:
            sel = st.selectbox("File", all_files, key="edit_sel")
            mode = st.radio("Action", ["Overwrite", "Append"], horizontal=True)
            p = resolve(sel)
            try:
                current = p.read_text(encoding="utf-8") if mode == "Overwrite" else ""
                editable = True
            except UnicodeDecodeError:
                current, editable = "", False
                st.warning("This file isn't plain text, so it can't be edited here.")
            if editable:
                new_text = st.text_area(
                    "Content" if mode == "Overwrite" else "Text to add",
                    value=current,
                    height=220,
                    key=f"edit_{sel}_{mode}",
                )
                if st.button("Save changes"):
                    with open(p, "w" if mode == "Overwrite" else "a", encoding="utf-8") as fh:
                        fh.write(new_text)
                    notify("success", f"Saved '{sel}'.")
 
    with t_rename:
        if not all_files:
            st.info("No files yet.")
        else:
            with st.form("rename_file", clear_on_submit=True):
                old = st.selectbox("File", all_files)
                new = st.text_input("New name with extension")
                submitted = st.form_submit_button("Rename file")
            if submitted:
                try:
                    if not new.strip():
                        st.error("Enter a new name.")
                    else:
                        target = resolve(new.strip())
                        if target.exists():
                            st.error(f"'{new}' already exists.")
                        else:
                            resolve(old).rename(target)
                            notify("success", f"Renamed '{old}' to '{new}'.")
                except (ValueError, OSError) as e:
                    st.error(str(e))
 
    with t_delete:
        if not all_files:
            st.info("No files to delete.")
        else:
            sel = st.selectbox("File", all_files, key="del_sel")
            ok = st.checkbox(f"Yes, delete '{sel}'")
            st.markdown("<div class='danger'>", unsafe_allow_html=True)
            clicked = st.button("Delete file", disabled=not ok)
            st.markdown("</div>", unsafe_allow_html=True)
            if clicked:
                try:
                    resolve(sel).unlink()
                    notify("success", f"Deleted '{sel}'.")
                except OSError as e:
                    st.error(f"Could not delete the file: {e}")
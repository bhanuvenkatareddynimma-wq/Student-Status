import streamlit as st
import sqlite3
import os
from PIL import Image
import base64
import cv2
import numpy as np
import re

def get_donut_chart_html(marks_text):
    numbers = re.findall(r'\d+', str(marks_text))
    percentage = min(int(numbers[0]), 100) if numbers else 0
    
    html_string = f"""
    <div style="position: relative; width: 100%; max-width: 100px; aspect-ratio: 1/1; margin: 0 auto;">
      <svg viewBox="0 0 36 36" style="width: 100%; height: 100%;">
        <path stroke="#cbd5e1" stroke-width="3.8" stroke-dasharray="100, 100" fill="none" d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" />
        <path stroke="url(#gradient)" stroke-width="3.8" stroke-dasharray="{percentage}, 100" fill="none" stroke-linecap="round" d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" />
        <defs>
          <linearGradient id="gradient" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stop-color="#b026ff" />
            <stop offset="100%" stop-color="#0022ff" />
          </linearGradient>
        </defs>
      </svg>
      <div style="position: absolute; top: 0; left: 0; width: 100%; height: 100%; display: flex; align-items: center; justify-content: center;">
        <span style="font-size: 22px; font-weight: 800; color: #1e293b;">{percentage}</span>
      </div>
    </div>
    """
    return html_string.replace('\n', ' ')

def save_cropped_face(image_file, output_path):
    img_bytes = image_file.getbuffer()
    nparr = np.frombuffer(img_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    if img is not None:
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)
        
        if len(faces) > 0:
            # Get largest face
            x, y, w, h = sorted(faces, key=lambda f: f[2]*f[3], reverse=True)[0]
            
            # Make a square crop adding padding around the face
            padding_x = int(w * 0.4)
            padding_y = int(h * 0.6)
            
            # Ensure coordinates are within image boundaries
            height, width = img.shape[:2]
            x1 = max(0, x - padding_x)
            y1 = max(0, y - padding_y)
            x2 = min(width, x + w + padding_x)
            y2 = min(height, y + h + padding_y)
            
            # Crop image
            face_img = img[int(y1):int(y2), int(x1):int(x2)]
            cv2.imwrite(output_path, face_img)
            return True

    # Fallback if no face detected or OpenCV decode fails
    with open(output_path, "wb") as f:
        f.write(img_bytes)
    return False

# Configuration
DATABASE = 'student_data.db'
UPLOAD_FOLDER = os.path.join('static', 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

STUDENT_PASSWORD = '12345'
TEACHER_PASSWORD = '113355'

# Database Setup
def init_db():
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            marks TEXT NOT NULL,
            image_filename TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

def get_connection():
    return sqlite3.connect(DATABASE)

# Session State for Authentication
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.role = None
if 'page' not in st.session_state:
    st.session_state.page = 'home'

def set_background(image_path):
    if os.path.exists(image_path):
        with open(image_path, "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode()
        st.markdown(
            f"""
            <style>
            .stApp {{
                background-image: url("data:image/jpeg;base64,{encoded_string}");
                background-size: contain;
                background-position: center;
                background-repeat: no-repeat;
                background-attachment: fixed;
                background-color: #; /* Soft blue border padding */
            }}
            header {{background-color: transparent !important;}}
            /* Hide the default top padding of Streamlit so the poster touches the very top edge */
            .block-container {{ padding-top: 0rem !important; }}
            
            /* GORGEOUS HOME BUTTON STYLING */
            div.stButton > button {{
                background: linear-gradient(90deg, #ff8a00, #e52e71);
                color: white;
                font-size: 24px;
                font-weight: bold;
                border-radius: 50px;
                border: none;
                padding: 12px 30px;
                box-shadow: 0 4px 15px rgba(229, 46, 113, 0.5);
                transition: all 0.3s ease;
            }}
            div.stButton > button:hover {{
                transform: scale(1.05);
                box-shadow: 0 8px 25px rgba(229, 46, 113, 0.8);
                color: white;
                border: none;
            }}
            </style>
            """,
            unsafe_allow_html=True
        )

def home_page():
    image_path = 'background.jpeg'
    if os.path.exists(image_path):
        with open(image_path, "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode()
            
        st.markdown(
            f"""
            <style>
            .stApp {{ background-color: #0b1f42; }}
            .block-container {{ padding: 0rem !important; max-width: 100% !important; }}
            header {{background-color: transparent !important;}}
            
            /* Fix the button a little bit to the left side */
            div.stButton {{
                position: fixed !important;
                right: 10% !important;
                bottom: 20% !important; 
                z-index: 99999 !important;
                width: auto !important;
            }}
            
            /* GORGEOUS HOME BUTTON STYLING */
            div.stButton > button {{
                background: linear-gradient(90deg, #ff8a00, #e52e71);
                color: white;
                font-size: 24px;
                font-weight: bold;
                border-radius: 50px;
                border: none;
                padding: 15px 35px;
                box-shadow: 0 4px 15px rgba(0,0,0, 0.7);
                transition: all 0.3s ease;
            }}
            div.stButton > button:hover {{
                transform: scale(1.05);
                box-shadow: 0 8px 25px rgba(0,0,0, 0.9);
                color: white;
                border: none;
            }}
            </style>
            <!-- Render the poster inline stretching fully so natural scroll builds natively -->
            <img src="data:image/jpeg;base64,{encoded_string}" style="width: 100vw; height: auto; display: block; margin: 0;">
            """,
            unsafe_allow_html=True
        )
    else:
        st.warning("Poster image missing. Please ensure background.jpeg is in the folder.")
        
    if st.button("Goto Portal ➡️"):
        st.session_state.page = 'login'
        st.rerun()

def login():
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');
        html, body, [class*="css"] { font-family: 'Inter', sans-serif !important; }
        h1, h2, h3, h4, h5, h6, label, p, .stMarkdownContainer { color: #0f172a !important; }
        
        /* Hide browser-native password reveal icons to prevent double-eye bug */
        input::-ms-reveal,
        input::-ms-clear,
        input[type="password"]::-ms-reveal,
        input[type="password"]::-ms-clear {
            display: none !important;
        }
        
        /* Hide 'Press Enter to apply' text which overlaps with password eye icon */
        div[data-testid="InputInstructions"] {
            display: none !important;
        }
        
        .stApp {
            background: linear-gradient(135deg, #ff7e5f, #feb47b);
        }
        /* Sleek buttons */
        div.stButton > button, div.stButton > button p {
            background-color: #2c3e50 !important;
            color: #ecf0f1 !important;
            border-radius: 8px;
            border: 2px solid #34495e;
            font-weight: bold;
            transition: 0.2s;
        }
        div.stButton > button:hover, div.stButton > button:hover p {
            background-color: #34495e !important;
            border-color: #2c3e50;
            color: #ffffff !important;
        }
        </style>
    """, unsafe_allow_html=True)
    
    st.title("Student Status Management System")
    st.subheader("Login Portal")
    
    if st.button("⬅️ Back to Home"):
        st.session_state.page = 'home'
        st.rerun()
        
    password = st.text_input("Enter Portal Password", type="password")
    
    if st.button("Login to Portal"):
        if password == STUDENT_PASSWORD:
            st.session_state.logged_in = True
            st.session_state.role = 'student'
            st.rerun()
        elif password == TEACHER_PASSWORD:
            st.session_state.logged_in = True
            st.session_state.role = 'teacher'
            st.rerun()
        else:
            st.error("Invalid password. Please try again.")

def logout():
    st.session_state.logged_in = False
    st.session_state.role = None
    st.session_state.page = 'home'
    st.rerun()

def student_portal():
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');
        html, body, [class*="css"] { font-family: 'Inter', sans-serif !important; }
        h1, h2, h3, h4, h5, h6, label, p, .stMarkdownContainer { color: #0f172a !important; }
        
        .stApp {
            background: linear-gradient(135deg, #a1ffce, #faffd1); /* Fresh mint gradient */
        }
        /* Interactive rounded cards */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            border: 2px solid #bbf7d0 !important;
            border-radius: 20px !important;
            background-color: #ffffff;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        }
        /* Friendly green rounded buttons */
        div.stButton > button, div.stButton > button p {
            background-color: #22c55e !important;
            color: #ffffff !important;
            border-radius: 25px;
            border: none;
            box-shadow: 0 2px 4px rgba(34, 197, 94, 0.4);
            transition: 0.2s;
        }
        div.stButton > button:hover, div.stButton > button:hover p {
            background-color: #16a34a !important;
            color: #ffffff !important;
        }
        /* Force 1:1 Aspect Ratio Square Image Cropping */
        div[data-testid="stImage"] img {
            aspect-ratio: 1 / 1;
            object-fit: cover !important;
            border-radius: 12px;
        }
        </style>
        """, unsafe_allow_html=True)

    st.title("👨‍🎓 Student Portal - Academic Records")
    st.write("Read-only access to all student information.")
    
    if st.button("Logout", key="student_logout"):
        logout()
        
    st.divider()
    
    search_query = st.text_input("🔍 Search Student by Name", "", placeholder="Type name to filter...")
    
    conn = get_connection()
    c = conn.cursor()
    if search_query:
        c.execute('SELECT * FROM students WHERE name LIKE ?', (f'%{search_query}%',))
    else:
        c.execute('SELECT * FROM students')
    students = c.fetchall()
    conn.close()
    
    if not students:
        st.info("No student records found.")
        return
        
    for student in students:
        img_b64 = ""
        if student[3]:
            img_path = os.path.join(UPLOAD_FOLDER, student[3])
            if os.path.exists(img_path):
                with open(img_path, "rb") as f:
                    img_b64 = base64.b64encode(f.read()).decode()
        
        avatar_html = f'<img src="data:image/jpeg;base64,{img_b64}" style="width: 100%; height: 100%; object-fit: cover;">' if img_b64 else '<span style="font-size: 35px; margin:0;">👤</span>'
        
        card_html = f"""
        <div style="display: flex; align-items: center; justify-content: space-between; background-color: #ffffff; padding: 15px; border-radius: 15px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 2px solid #bbf7d0; margin-bottom: 15px;">
            <div style="display: flex; align-items: center; gap: 15px;">
                <div style="width: 70px; height: 70px; border-radius: 12px; overflow: hidden; display: flex; align-items: center; justify-content: center; background: #f1f5f9; flex-shrink: 0;">
                    {avatar_html}
                </div>
                <div>
                    <h3 style="margin: 0; color: #1e293b; font-size: 20px;">{student[1]}</h3>
                    <p style="margin: 5px 0 0 0; color: #64748b; font-size: 16px; font-weight: 600;">Marks: {student[2]}</p>
                </div>
            </div>
            <div style="width: 80px; flex-shrink: 0;">
                {get_donut_chart_html(student[2])}
            </div>
        </div>
        """
        st.markdown(card_html.replace('\n', ' '), unsafe_allow_html=True)

def teacher_portal():
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');
        html, body, [class*="css"] { font-family: 'Inter', sans-serif !important; }
        h1, h2, h3, h4, h5, h6, label, p, .stMarkdownContainer, .stTabs button p { color: #010b1a !important; }
        
        .stApp {
            background: linear-gradient(135deg, #f5efff 0%, #e5d4ff 100%); /* Elegant light violet */
            background-attachment: fixed;
        }
        /* Soft, elegant data boxes */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            border: 1px solid #d8b4fe !important;
            border-radius: 16px !important;
            background-color: rgba(255, 255, 255, 0.85); /* Semi-transparent */
            backdrop-filter: blur(10px);
            border-left: 6px solid #9333ea !important; /* Vibrant violet left border accent */
            box-shadow: 0 10px 25px -5px rgba(147, 51, 234, 0.15), 0 8px 10px -6px rgba(147, 51, 234, 0.1);
        }
        /* Stylish violet buttons */
        div.stButton > button, div.stButton > button p {
            background: linear-gradient(90deg, #9333ea, #c084fc) !important;
            color: #ffffff !important;
            border-radius: 30px;
            border: none;
            text-transform: uppercase;
            font-size: 14px;
            font-weight: 700;
            box-shadow: 0 4px 14px 0 rgba(147, 51, 234, 0.39);
            transition: all 0.3s ease;
        }
        div.stButton > button:hover, div.stButton > button:hover p {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(147, 51, 234, 0.6);
            background: linear-gradient(90deg, #7e22ce, #a855f7) !important;
            color: #ffffff !important;
        }
        /* Make tabs beautifully styled */
        .stTabs [data-baseweb="tab-list"] {
            background-color: rgba(255, 255, 255, 0.5);
            border-radius: 12px;
            padding: 5px;
            box-shadow: inset 0 2px 4px rgba(0,0,0,0.05);
        }
        .stTabs [data-baseweb="tab"] {
            border-radius: 8px;
            padding: 10px 20px;
            color: #6b21a8 !important;
            font-weight: 600;
            background-color: transparent !important;
        }
        .stTabs [aria-selected="true"] {
            background-color: #ffffff !important;
            box-shadow: 0 4px 6px rgba(147, 51, 234, 0.1);
            color: #9333ea !important;
        }
        /* Force 4x4 (1:1 Aspect Ratio) Square Image Cropping */
        div[data-testid="stImage"] img {
            aspect-ratio: 1 / 1;
            object-fit: cover !important;
            border-radius: 12px;
            box-shadow: 0 4px 10px rgba(0,0,0,0.1);
        }
        /* Beautiful Form Styling */
        [data-testid="stForm"] {
            background-color: rgba(255, 255, 255, 0.6) !important;
            border: 2px solid #e9d5ff !important;
            border-radius: 20px !important;
            padding: 25px !important;
            box-shadow: 0 8px 30px rgba(147, 51, 234, 0.08) !important;
            backdrop-filter: blur(12px) !important;
        }
        /* Stylish Input Fields */
        [data-testid="stTextInput"] div[data-baseweb="input"] {
            background-color: #ffffff !important;
            border-radius: 12px !important;
            border: 1px solid #d8b4fe !important;
            box-shadow: inset 0 2px 4px rgba(147, 51, 234, 0.05) !important;
            transition: all 0.3s ease !important;
        }
        [data-testid="stTextInput"] div[data-baseweb="input"]:focus-within {
            border-color: #9333ea !important;
            box-shadow: 0 0 0 2px rgba(147, 51, 234, 0.2) !important;
            background-color: #fcfaff !important;
        }
        /* File Uploader Stylish Drag/Drop */
        [data-testid="stFileUploader"] section {
            background-color: rgba(255, 255, 255, 0.7) !important;
            border: 2px dashed #c084fc !important;
            border-radius: 16px !important;
            padding: 20px !important;
        }
        [data-testid="stFileUploader"] section:hover {
            border-color: #9333ea !important;
            background-color: rgba(243, 232, 255, 0.9) !important;
        }
        /* Subheaders and text */
        .stMarkdown h3 {
            color: #581c87 !important;
            font-weight: 800 !important;
        }
        </style>
    """, unsafe_allow_html=True)

    st.title("👨‍🏫 Teacher Portal - Dashboard")
    st.write("Full administrative access to student records.")
    
    if st.button("Logout", key="teacher_logout"):
        logout()
        
    st.divider()
    
    tab1, tab2 = st.tabs(["📋 View & Manage Students", "➕ Add New Student"])
    
    with tab2:
        st.subheader("Add a New Student Record")
        with st.form("add_student_form", clear_on_submit=True):
            name = st.text_input("Student Name")
            marks = st.text_input("Marks / Scores")
            image_file = st.file_uploader("Upload Profile Image (Optional)", type=['jpg', 'jpeg', 'png'])
            
            submitted = st.form_submit_button("Submit Record")
            
            if submitted:
                if name.strip() and marks.strip():
                    image_filename = None
                    if image_file is not None:
                        image_filename = image_file.name
                        save_cropped_face(image_file, os.path.join(UPLOAD_FOLDER, image_filename))
                            
                    conn = get_connection()
                    c = conn.cursor()
                    c.execute('INSERT INTO students (name, marks, image_filename) VALUES (?, ?, ?)',
                              (name, marks, image_filename))
                    conn.commit()
                    conn.close()
                    st.success(f"Added record for {name} successfully!")
                    st.rerun()
                else:
                    st.error("Please fill in both the Student Name and Marks.")
                    
    with tab1:
        st.subheader("Existing Student Records")
        
        search_query = st.text_input("🔍 Search Student by Name", "", placeholder="Type name to filter...", key="teacher_search")
        
        conn = get_connection()
        c = conn.cursor()
        if search_query:
            c.execute('SELECT * FROM students WHERE name LIKE ?', (f'%{search_query}%',))
        else:
            c.execute('SELECT * FROM students')
        students = c.fetchall()
        conn.close()
        
        if not students:
            st.info("No students found in the database. Add some from the 'Add New Student' tab.")
        else:
            for student in students:
                img_b64 = ""
                if student[3]:
                    img_path = os.path.join(UPLOAD_FOLDER, student[3])
                    if os.path.exists(img_path):
                        with open(img_path, "rb") as f:
                            img_b64 = base64.b64encode(f.read()).decode()
                
                avatar_html = f'<img src="data:image/jpeg;base64,{img_b64}" style="width: 100%; height: 100%; object-fit: cover;">' if img_b64 else '<span style="font-size: 30px; margin:0;">👤</span>'
                
                card_html = f"""
                <div style="display: flex; align-items: center; justify-content: space-between; background-color: rgba(255, 255, 255, 0.9); padding: 15px; border-radius: 16px; border-left: 6px solid #9333ea; border-right: 1px solid #e9d5ff; border-top: 1px solid #e9d5ff; border-bottom: 1px solid #e9d5ff; box-shadow: 0 4px 15px rgba(147, 51, 234, 0.1); margin-top: 15px; margin-bottom: -15px; position: relative; z-index: 10; backdrop-filter: blur(10px);">
                    <div style="display: flex; align-items: center; gap: 15px;">
                        <div style="width: 55px; height: 55px; border-radius: 12px; overflow: hidden; display: flex; align-items: center; justify-content: center; background: #f3e8ff; flex-shrink: 0; box-shadow: inset 0 2px 4px rgba(147, 51, 234, 0.1);">
                            {avatar_html}
                        </div>
                        <div>
                            <h4 style="margin: 0; color: #0f172a; font-size: 18px;">{student[1]}</h4>
                            <p style="margin: 2px 0 0 0; color: #475569; font-size: 14px;">Marks: {student[2]}</p>
                        </div>
                    </div>
                </div>
                """
                st.markdown(card_html.replace('\n', ' '), unsafe_allow_html=True)
                
                with st.expander("✏️ Edit / Delete Record", expanded=False):
                    with st.form(f"update_form_{student[0]}"):
                        new_name = st.text_input("Update Name", value=student[1])
                        new_marks = st.text_input("Update Marks", value=student[2])
                        new_image = st.file_uploader("Change Image", type=['jpg', 'jpeg', 'png'], key=f"img_{student[0]}")
                        
                        if st.form_submit_button("Save Changes"):
                            conn = get_connection()
                            c = conn.cursor()
                            if new_image is not None:
                                filename = new_image.name
                                save_cropped_face(new_image, os.path.join(UPLOAD_FOLDER, filename))
                                c.execute('UPDATE students SET name=?, marks=?, image_filename=? WHERE id=?', 
                                          (new_name, new_marks, filename, student[0]))
                            else:
                                c.execute('UPDATE students SET name=?, marks=? WHERE id=?', 
                                          (new_name, new_marks, student[0]))
                            conn.commit()
                            conn.close()
                            st.success("Record updated!")
                            st.rerun()
                    
                    if st.button("🗑️ Delete Record", key=f"delete_{student[0]}"):
                        conn = get_connection()
                        c = conn.cursor()
                        c.execute('DELETE FROM students WHERE id=?', (student[0],))
                        conn.commit()
                        conn.close()
                        st.warning(f"Deleted {student[1]}")
                        st.rerun()

# --- App Routing ---
if not st.session_state.logged_in:
    if st.session_state.page == 'home':
        home_page()
    else:
        login()
else:
    if st.session_state.role == 'student':
        student_portal()
    elif st.session_state.role == 'teacher':
        teacher_portal()

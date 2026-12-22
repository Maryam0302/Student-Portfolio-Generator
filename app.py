import streamlit as st

from database import (
    init_db,
    create_user,
    authenticate_user,
    get_portfolio,
    save_portfolio,
    username_exists
)

from utils.pdf_generator import build_portfolio_pdf


# =========================================
# 1. PAGE CONFIGURATION
# =========================================

st.set_page_config(
    page_title="Student Portfolio Generator",
    page_icon="🎓",
    layout="wide"
)

# Initialize database
init_db()


# =========================================
# 2. SESSION STATE
# =========================================

for key, value in {
    "user_id": None,
    "username": None
}.items():

    if key not in st.session_state:
        st.session_state[key] = value


# =========================================
# 3. HELPER FUNCTIONS
# =========================================

def lines_to_list(text):

    return [
        x.strip()
        for x in text.splitlines()
        if x.strip()
    ]


def list_to_text(items):

    return "\n".join(items or [])


def default_portfolio():

    return {
        "full_name": st.session_state.username,
        "headline": "Student | Curious Learner",
        "email": "",
        "phone": "",
        "location": "",
        "about": "",
        "education": [],
        "skills": [],
        "projects": [],
        "achievements": [],
        "interests": [],
        "linkedin": "",
        "github": ""
    }


# =========================================
# 4. LOGIN AND REGISTRATION
# =========================================

if st.session_state.user_id is None:

    st.title("🎓 Student Portfolio Generator")

    st.write(
        "Create an account, build your portfolio, "
        "save it, preview it, and download it."
    )

    login, signup = st.tabs([
        "Log in",
        "Create account"
    ])

    # LOGIN FORM

    with login:

        with st.form("login_form"):

            username = st.text_input("Username")

            password = st.text_input(
                "Password",
                type="password"
            )

            submit = st.form_submit_button(
                "Log in",
                type="primary"
            )

        if submit:

            user = authenticate_user(
                username.strip(),
                password
            )

            if user:

                st.session_state.user_id = user["id"]

                st.session_state.username = user["username"]

                st.rerun()

            else:

                st.error(
                    "Incorrect username or password."
                )

    # REGISTRATION FORM

    with signup:

        with st.form("signup_form"):

            new_username = st.text_input(
                "Choose a username"
            )

            new_password = st.text_input(
                "Choose a password",
                type="password"
            )

            confirm = st.text_input(
                "Confirm password",
                type="password"
            )

            create = st.form_submit_button(
                "Create account",
                type="primary"
            )

        if create:

            if len(new_username.strip()) < 3:

                st.error(
                    "Username must have at least 3 characters."
                )

            elif len(new_password) < 8:

                st.error(
                    "Password must have at least 8 characters."
                )

            elif new_password != confirm:

                st.error(
                    "Passwords do not match."
                )

            elif username_exists(new_username.strip()):

                st.error(
                    "Username already exists."
                )

            else:

                st.session_state.user_id = create_user(
                    new_username.strip(),
                    new_password
                )

                st.session_state.username = new_username.strip()

                st.rerun()

    st.stop()


# =========================================
# 5. LOAD STUDENT DATA
# =========================================

data = get_portfolio(
    st.session_state.user_id
) or default_portfolio()


# =========================================
# 6. SIDEBAR NAVIGATION
# =========================================

with st.sidebar:

    st.title("🎓 Portfolio Builder")

    st.write(
        f"Signed in as **{st.session_state.username}**"
    )

    page = st.radio(
        "Navigate",
        [
            "Dashboard",
            "Personal Details",
            "Education",
            "Skills & Interests",
            "Projects",
            "Achievements",
            "Preview & Download"
        ]
    )

    if st.button(
        "Log out",
        use_container_width=True
    ):

        st.session_state.user_id = None

        st.session_state.username = None

        st.rerun()


st.title("Student Portfolio Generator")


# =========================================
# 7. DASHBOARD
# =========================================

if page == "Dashboard":

    st.subheader(
        f"Welcome, {data.get('full_name') or st.session_state.username}!"
    )

    st.write(
        "Complete the sections in the sidebar. "
        "Your changes are saved in a local SQLite database."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Education entries",
        len(data["education"])
    )

    col2.metric(
        "Skills",
        len(data["skills"])
    )

    col3.metric(
        "Projects",
        len(data["projects"])
    )

    st.subheader("Portfolio checklist")

    checklist = [
        (
            "Personal introduction",
            bool(data["full_name"] and data["about"])
        ),
        ("Education", bool(data["education"])),
        ("Skills", bool(data["skills"])),
        ("Projects", bool(data["projects"])),
        ("Achievements", bool(data["achievements"]))
    ]

    for label, done in checklist:

        st.write(
            ("✅ " if done else "⬜ ") + label
        )

    st.info(
        "Start with Personal Details, then add your "
        "education, skills, projects, and achievements."
    )


# =========================================
# 8. PERSONAL DETAILS
# =========================================

elif page == "Personal Details":

    st.subheader("Personal Information")

    with st.form("personal"):

        full_name = st.text_input(
            "Full name",
            data.get("full_name", "")
        )

        headline = st.text_input(
            "Professional headline",
            data.get("headline", "")
        )

        email = st.text_input(
            "Email",
            data.get("email", "")
        )

        phone = st.text_input(
            "Phone (optional)",
            data.get("phone", "")
        )

        location = st.text_input(
            "City / Country",
            data.get("location", "")
        )

        about = st.text_area(
            "About me",
            data.get("about", ""),
            height=160
        )

        linkedin = st.text_input(
            "LinkedIn URL (optional)",
            data.get("linkedin", "")
        )

        github = st.text_input(
            "GitHub URL (optional)",
            data.get("github", "")
        )

        save = st.form_submit_button(
            "Save personal details",
            type="primary"
        )

    if save:

        data.update({

            "full_name": full_name.strip(),

            "headline": headline.strip(),

            "email": email.strip(),

            "phone": phone.strip(),

            "location": location.strip(),

            "about": about.strip(),

            "linkedin": linkedin.strip(),

            "github": github.strip()

        })

        save_portfolio(
            st.session_state.user_id,
            data
        )

        st.success(
            "Personal details saved successfully!"
        )


# =========================================
# 9. EDUCATION
# =========================================

elif page == "Education":

    st.subheader("Education")

    st.caption(
        "Enter one entry per line: "
        "Qualification | Institution | Years | Details"
    )

    value = st.text_area(
        "Education entries",
        list_to_text(data["education"]),
        height=220,

        placeholder=(
            "BS Computer Science | ABC University | "
            "2022-2026 | Programming and databases"
        )
    )

    if st.button(
        "Save education",
        type="primary"
    ):

        data["education"] = lines_to_list(value)

        save_portfolio(
            st.session_state.user_id,
            data
        )

        st.success("Education saved!")


# =========================================
# 10. SKILLS AND INTERESTS
# =========================================

elif page == "Skills & Interests":

    st.subheader("Skills")

    skills = st.text_area(
        "Enter one skill per line",

        list_to_text(data["skills"]),

        height=160,

        placeholder=(
            "Python\n"
            "Communication\n"
            "Research\n"
            "Teamwork"
        )
    )

    st.subheader("Interests")

    interests = st.text_area(
        "Enter one interest per line",

        list_to_text(data["interests"]),

        height=130
    )

    if st.button(
        "Save skills and interests",
        type="primary"
    ):

        data["skills"] = lines_to_list(skills)

        data["interests"] = lines_to_list(interests)

        save_portfolio(
            st.session_state.user_id,
            data
        )

        st.success(
            "Skills and interests saved!"
        )


# =========================================
# 11. PROJECTS
# =========================================

elif page == "Projects":

    st.subheader("My Projects")

    st.caption(
        "Enter one project per line: "
        "Project name | Description | Tools | Link"
    )

    value = st.text_area(
        "Project entries",

        list_to_text(data["projects"]),

        height=260,

        placeholder=(
            "Portfolio Website | A site to showcase "
            "my work | Python, Streamlit | "
            "https://github.com/username/project"
        )
    )

    if st.button(
        "Save projects",
        type="primary"
    ):

        data["projects"] = lines_to_list(value)

        save_portfolio(
            st.session_state.user_id,
            data
        )

        st.success("Projects saved!")


# =========================================
# 12. ACHIEVEMENTS
# =========================================

elif page == "Achievements":

    st.subheader("Achievements and Certificates")

    value = st.text_area(
        "Enter one achievement per line",

        list_to_text(data["achievements"]),

        height=220,

        placeholder=(
            "Python Certificate - ABC Institute, 2025\n"
            "Science Exhibition Award, 2024"
        )
    )

    if st.button(
        "Save achievements",
        type="primary"
    ):

        data["achievements"] = lines_to_list(value)

        save_portfolio(
            st.session_state.user_id,
            data
        )

        st.success("Achievements saved!")


# =========================================
# 13. PORTFOLIO PREVIEW
# =========================================

elif page == "Preview & Download":

    st.subheader("Portfolio Preview")

    st.markdown(
        f"# {data.get('full_name') or 'Your Name'}"
    )

    st.markdown(
        f"### {data.get('headline') or 'Student'}"
    )

    contact = " · ".join(
        x for x in [
            data.get("location"),
            data.get("email"),
            data.get("phone")
        ] if x
    )

    if contact:
        st.caption(contact)

    st.divider()

    sections = [
        ("About Me", "about"),
        ("Education", "education"),
        ("Skills", "skills"),
        ("Projects", "projects"),
        ("Achievements", "achievements"),
        ("Interests", "interests")
    ]

    for title, key in sections:

        st.subheader(title)

        value = data.get(key, [])

        if isinstance(value, list):

            if value:

                for item in value:

                    st.write("• " + item)

            else:

                st.caption("Not added yet.")

        else:

            st.write(value or "Not added yet.")

    for title, key in [
        ("LinkedIn", "linkedin"),
        ("GitHub", "github")
    ]:

        if data.get(key):

            st.write(
                f"**{title}:** {data[key]}"
            )

    # Generate PDF

    pdf = build_portfolio_pdf(data)

    st.download_button(

        "⬇️ Download portfolio as PDF",

        pdf,

        file_name=(
            f"{(data.get('full_name') or 'student').replace(' ', '_')}"
            "_portfolio.pdf"
        ),

        mime="application/pdf",

        type="primary"

    )


# =========================================
# END OF APPLICATION
# =========================================

st.sidebar.caption(
    "Your portfolio is stored in a local SQLite database."
)

import streamlit as st
from urllib.parse import urlparse

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Phishing URL Detector",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# 2. SESSION STATE
# ==========================================

defaults = {
    "scan_status": None,
    "last_url": "",
    "total_scans": 0
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ==========================================
# 3. CUSTOM CSS
# ==========================================

st.markdown("""
<style>

/* Main background */
.stApp {
    background:
        radial-gradient(circle at 85% 10%,
        rgba(177, 151, 225, 0.20), transparent 30%),
        radial-gradient(circle at 10% 90%,
        rgba(176, 196, 239, 0.20), transparent 30%),
        #F5F2FB;
}

/* Main container */
.block-container {
    max-width: 1250px;
    padding-top: 2.5rem;
    padding-bottom: 3rem;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #29263F 0%,
        #37304F 100%
    );
}

section[data-testid="stSidebar"] * {
    color: #F5F1FF;
}

section[data-testid="stSidebar"] hr {
    border-color: #514967;
}

/* Main headings */
h1, h2, h3 {
    color: #332B49 !important;
}

p, label {
    color: #625B73;
}

/* Brand */
.brand-title {
    color: #FFFFFF;
    font-size: 19px;
    font-weight: 700;
    letter-spacing: 0.5px;
}

.brand-caption {
    color: #BDB3D7;
    font-size: 11px;
    letter-spacing: 2px;
}

/* Header */
.hero-card {
    background: linear-gradient(
        120deg,
        #E7DDF8 0%,
        #F5F0FC 55%,
        #E4ECFC 100%
    );
    border: 1px solid #E1D8F0;
    border-radius: 22px;
    padding: 30px;
    box-shadow: 0 8px 28px rgba(86, 68, 125, 0.07);
}

/* Scanner and analysis cards */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255,255,255,0.90);
    border: 1px solid #E6DFF0;
    border-radius: 18px;
}

/* Metrics */
div[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E8E0F1;
    border-radius: 14px;
    padding: 18px;
}

div[data-testid="stMetricLabel"] {
    color: #81758F;
}

div[data-testid="stMetricValue"] {
    color: #7660B0;
}

/* Input */
div[data-testid="stTextInput"] input {
    background: #FBFAFE;
    border: 1px solid #DCD2EC;
    border-radius: 10px;
    min-height: 48px;
    color: #39304D;
}

/* Button */
div.stButton > button {
    background: linear-gradient(
        110deg,
        #8E76C6,
        #7662B1
    );
    color: white !important;
    border: none;
    border-radius: 10px;
    min-height: 46px;
    font-weight: 650;
    box-shadow: 0 4px 13px rgba(118, 98, 177, 0.20);
}

div.stButton > button:hover {
    background: #66519E;
    color: white !important;
}

/* Section labels */
.section-label {
    color: #8A78AE;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
}

/* Security status */
.status-card {
    background: linear-gradient(
        135deg,
        #F0EAF9,
        #EAF0FC
    );
    border: 1px solid #E0D7EF;
    border-radius: 16px;
    padding: 20px;
}

/* Footer */
.footer {
    color: #968BA8;
    font-size: 11px;
    text-align: center;
    letter-spacing: 1.5px;
}

/* Divider */
hr {
    border-color: #E5DDED !important;
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# 4. SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("## 🛡️")

    st.markdown(
        '<div class="brand-title">PHISHING<br>DETECTOR</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="brand-caption">CYBER SECURITY SYSTEM</div>',
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown("### ◈ Navigation")

    st.markdown("🔎  URL Scanner")

    st.markdown("🛡️  Security Analysis")

    st.divider()

    st.markdown("### SYSTEM STATUS")

    st.success("Scanner interface active")

    st.caption("AI Academy Changemakers")

# ==========================================
# 5. HEADER
# ==========================================

st.markdown(
    '<div class="section-label">CYBERSECURITY INTELLIGENCE</div>',
    unsafe_allow_html=True
)

st.markdown("")

with st.container(border=True):

    header_col1, header_col2 = st.columns([4, 1])

    with header_col1:

        st.markdown("## 🛡️ Phishing URL Detector")

        st.write(
            "Identify suspicious links and protect your "
            "digital environment."
        )

        st.caption(
            "URL SCANNING  •  THREAT DETECTION  •  DIGITAL PROTECTION"
        )

    with header_col2:

        st.markdown("")

        st.markdown(
            "<div style='font-size:65px; text-align:center;'>"
            "🔐</div>",
            unsafe_allow_html=True
        )

# ==========================================
# 6. URL SCANNER
# ==========================================

st.markdown("")

st.markdown(
    '<div class="section-label">01 / URL SCANNER</div>',
    unsafe_allow_html=True
)

st.markdown("## Scan a website")

st.write(
    "Enter the website address you want to analyze."
)

with st.container(border=True):

    st.markdown("### 🔗 Website URL")

    url = st.text_input(
        "Enter URL",
        placeholder="https://example.com",
        label_visibility="collapsed",
        key="url_input"
    )

    scan_button = st.button(
        "🛡️  Scan URL",
        use_container_width=True
    )

    st.caption(
        "Enter a complete website address beginning with "
        "http:// or https://"
    )

# ==========================================
# 7. URL VALIDATION
# ==========================================

if scan_button:

    entered_url = url.strip()

    if not entered_url:

        st.session_state.scan_status = "empty"

    else:

        try:
            parsed = urlparse(entered_url)

            valid_url = (
                parsed.scheme in ["http", "https"]
                and parsed.hostname is not None
                and "." in parsed.hostname
                and " " not in entered_url
            )

        except ValueError:
            valid_url = False

        if valid_url:

            st.session_state.last_url = entered_url
            st.session_state.scan_status = "valid"
            st.session_state.total_scans += 1

        else:

            st.session_state.scan_status = "invalid"

# ==========================================
# 8. VALIDATION FEEDBACK
# ==========================================

if st.session_state.scan_status == "empty":

    st.warning("Please enter a website URL.")

elif st.session_state.scan_status == "invalid":

    st.error(
        "Invalid URL format. Please enter a valid website address."
    )

# ==========================================
# 9. SECURITY ANALYSIS
# Appears only after successful scan
# ==========================================

if st.session_state.scan_status == "valid":

    st.markdown("")

    st.divider()

    st.markdown(
        '<div class="section-label">02 / SECURITY ANALYSIS</div>',
        unsafe_allow_html=True
    )

    st.markdown("## Security Scan Results")

    st.success("URL format successfully validated.")

    parsed = urlparse(st.session_state.last_url)

    # URL information
    info_col1, info_col2 = st.columns(2)

    with info_col1:

        with st.container(border=True):

            st.markdown("### 🔗 URL Information")

            st.write("**Website address**")

            st.code(st.session_state.last_url)

            st.write("**Domain**")

            st.write(parsed.netloc)

            st.write("**Protocol**")

            st.write(parsed.scheme.upper())

    with info_col2:

        with st.container(border=True):

            st.markdown("### 🛡️ Detection Status")

            st.info(
                "Awaiting machine learning classification."
            )

            st.metric(
                "Threat Classification",
                "Pending"
            )

            st.caption(
                "The ML model has not been connected yet."
            )

    # Future ML results
    st.markdown("")

    st.markdown("### Risk Assessment")

    risk_col1, risk_col2, risk_col3 = st.columns(3)

    with risk_col1:

        st.metric(
            "Risk Level",
            "Pending"
        )

    with risk_col2:

        st.metric(
            "Risk Score",
            "—"
        )

    with risk_col3:

        st.metric(
            "Confidence Score",
            "—"
        )

    st.caption(
        "Actual risk level, score and classification will "
        "be provided by the machine learning model."
    )

# ==========================================
# 10. FOOTER
# ==========================================

st.markdown("")

st.divider()

st.markdown(
    '<div class="footer">'
    '🛡️ PHISHING URL DETECTOR '
    '| AI ACADEMY CHANGEMAKERS'
    '</div>',
    unsafe_allow_html=True
)

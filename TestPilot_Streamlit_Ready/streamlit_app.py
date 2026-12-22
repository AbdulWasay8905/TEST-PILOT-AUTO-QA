import io
import subprocess
import sys
import streamlit as st
from app import inspect_and_execute
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.units import mm
from xml.sax.saxutils import escape

st.set_page_config(page_title="TestPilot | QA Workspace", page_icon="🧪", layout="wide")

@st.cache_resource(show_spinner=False)
def prepare_browser():
    # Streamlit Cloud does not run the Windows .bat launcher.
    # Install the Playwright Chromium binary once when the app starts.
    result = subprocess.run(
        [sys.executable, "-m", "playwright", "install", "chromium"],
        capture_output=True, text=True, timeout=240
    )
    if result.returncode != 0:
        raise RuntimeError((result.stderr or result.stdout or "Chromium installation failed")[-2500:])
    return True

def build_pdf(report):
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=13*mm, rightMargin=13*mm,
                            topMargin=14*mm, bottomMargin=14*mm)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="SmallCell", parent=styles["BodyText"], fontSize=7, leading=9))
    story = [
        Paragraph("TestPilot — Automatic Website Test Report", styles["Title"]),
        Spacer(1, 8),
        Paragraph(f"<b>Website:</b> {escape(report.get('url',''))}<br/>"
                  f"<b>Page title:</b> {escape(report.get('title') or '')}<br/>"
                  f"<b>Execution:</b> {escape(report.get('generated_at',''))}", styles["BodyText"]),
        Spacer(1, 12)
    ]
    summary = [["TEST CASES", "PASSED", "FAILED", "PASS RATE"],
               [str(report["total"]), str(report["passed"]), str(report["failed"]), f'{report["score"]}%']]
    table = Table(summary, colWidths=[40*mm]*4)
    table.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#087F5B")),
        ("TEXTCOLOR",(0,0),(-1,0),colors.white), ("ALIGN",(0,0),(-1,-1),"CENTER"),
        ("GRID",(0,0),(-1,-1),.4,colors.grey), ("TOPPADDING",(0,0),(-1,-1),7),
        ("BOTTOMPADDING",(0,0),(-1,-1),7)
    ]))
    story += [table, Spacer(1, 14), Paragraph("Test cases and execution results", styles["Heading2"])]
    rows = [["ID", "Test case", "Category", "Expected", "Actual", "Status"]]
    for case in report["cases"]:
        rows.append([escape(str(case.get("id",""))),
                     Paragraph(escape(str(case.get("name",""))), styles["SmallCell"]),
                     escape(str(case.get("group",""))),
                     Paragraph(escape(str(case.get("expected",""))), styles["SmallCell"]),
                     Paragraph(escape(str(case.get("actual",""))[:220]), styles["SmallCell"]),
                     escape(str(case.get("status","")))])
    detail = Table(rows, repeatRows=1, colWidths=[14*mm,39*mm,23*mm,38*mm,43*mm,16*mm])
    detail.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#087F5B")),
        ("TEXTCOLOR",(0,0),(-1,0),colors.white), ("GRID",(0,0),(-1,-1),.35,colors.HexColor("#DCE7E1")),
        ("FONTSIZE",(0,0),(-1,-1),7), ("VALIGN",(0,0),(-1,-1),"TOP"),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#F4F7F5")]),
        ("TOPPADDING",(0,0),(-1,-1),5), ("BOTTOMPADDING",(0,0),(-1,-1),5)
    ]))
    story += [detail, Spacer(1, 12), Paragraph("Detected defects", styles["Heading2"])]
    if not report["issues"]:
        story.append(Paragraph("No failed checks detected in this run.", styles["BodyText"]))
    for issue in report["issues"]:
        story.append(Paragraph(f"<b>{escape(str(issue.get('id','')))} · {escape(str(issue.get('title','')))}</b><br/>"
                               f"{escape(str(issue.get('details','')))}", styles["SmallCell"]))
        story.append(Spacer(1, 4))
    story.append(Paragraph("Testing scope and limitations", styles["Heading2"]))
    for note in report.get("notes", []):
        story.append(Paragraph("• " + escape(str(note)), styles["SmallCell"]))
    doc.build(story)
    return buf.getvalue()

st.markdown("""
<style>
.block-container{max-width:1220px;padding-top:2rem;padding-bottom:3rem}
.hero{padding:2rem 2.2rem;border-radius:20px;background:linear-gradient(120deg,#102a35,#145b52);color:white;margin-bottom:1.4rem}
.hero h1{font-size:2.65rem;line-height:1.1;margin:0 0 .6rem;color:white}
.hero p{font-size:1.05rem;color:#d7e8e4;margin:0}
.eyebrow{font-size:.72rem;letter-spacing:.16em;font-weight:800;color:#91e5cb;margin-bottom:.8rem}
div[data-testid="stMetric"]{background:#f7faf9;border:1px solid #e4ece9;padding:14px 16px;border-radius:14px}
.stButton>button{border-radius:10px;font-weight:700}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
 <div class="eyebrow">SOFTWARE TESTING & QUALITY ASSURANCE</div>
 <h1>TestPilot</h1>
 <p>Automatic website testing, test-case discovery and defect reporting — all in one workspace.</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 🧪 TestPilot")
    st.caption("QA COMMAND CENTER")
    st.divider()
    st.markdown("**How it works**")
    st.write("1. Enter a public website URL.")
    st.write("2. TestPilot inspects the page.")
    st.write("3. Automated checks are executed.")
    st.write("4. Review results and export a PDF.")
    st.divider()
    st.caption("Academic prototype · Test only websites you own or are authorized to assess.")

st.subheader("Start a new test run")
st.write("Enter a website address. TestPilot will discover test opportunities from the live page automatically.")
url = st.text_input("Website URL", placeholder="https://example.com", key="target_url")
c1, c2 = st.columns([1,5])
with c1:
    run = st.button("▶  Run tests", type="primary", use_container_width=True)
with c2:
    st.caption("Automatic discovery · Browser execution · Defect tracking · PDF report")

if run:
    if not url.strip():
        st.error("Please enter a website URL first.")
    else:
        try:
            with st.spinner("Preparing browser and executing automated QA checks…"):
                prepare_browser()
                report = inspect_and_execute(url.strip(), requirements=None)
            st.session_state["testpilot_report"] = report
            st.success("Test execution completed.")
        except Exception as exc:
            st.error(f"Test execution could not be completed: {exc}")

report = st.session_state.get("testpilot_report")
if report:
    st.divider()
    st.subheader("Execution overview")
    st.caption(f"Target: {report.get('final_url') or report.get('url')}  ·  {report.get('generated_at','')}")
    m1,m2,m3,m4 = st.columns(4)
    m1.metric("Test cases", report["total"])
    m2.metric("Passed", report["passed"])
    m3.metric("Failed / defects", report["failed"])
    m4.metric("Pass rate", f'{report["score"]}%')
    st.progress(max(0,min(100,report["score"]))/100)
    t1,t2,t3 = st.tabs(["Test cases", "Detected defects", "Testing scope"])
    with t1:
        st.dataframe(
            [{"Test ID":x.get("id"),"Test case":x.get("name"),"Category":x.get("group"),
              "Expected":x.get("expected"),"Actual":x.get("actual"),"Status":x.get("status")}
             for x in report["cases"]],
            use_container_width=True, hide_index=True
        )
    with t2:
        if report["issues"]:
            for issue in report["issues"]:
                st.error(f'{issue.get("id")} · {issue.get("title")}\n\n{issue.get("details")}')
        else:
            st.success("No failed checks were detected in this run.")
    with t3:
        for note in report.get("notes",[]):
            st.write("• " + note)
    st.download_button(
        "⬇  Download PDF test report",
        data=build_pdf(report),
        file_name="TestPilot_Test_Execution_Report.pdf",
        mime="application/pdf",
        type="primary"
    )
else:
    st.info("Your latest execution results will appear here after you run a test.")

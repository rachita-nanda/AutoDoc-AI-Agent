import streamlit as st
import os
from planner import TaskPlanner
from executor import Executor
from memory import Memory
from aggregator import Aggregator
from gmail_utils import create_service, send_email

#session state
#storing report and email info between reruns
if "polished_report" not in st.session_state:
    st.session_state.polished_report = None

if "files_generated" not in st.session_state:
    st.session_state.files_generated = False

if "receiver_email" not in st.session_state:
    st.session_state.receiver_email = ""

if "sender_email" not in st.session_state:
    st.session_state.sender_email = ""

#app config
st.set_page_config(page_title="AutoDoc AI", layout="centered")
st.title("📄 AutoDoc AI – Task Automation Agent")

#created folder to store uploaded pdfs
DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)

#initialize components
planner = TaskPlanner()
executor = Executor(max_retries=2)
memory = Memory()
aggregator = Aggregator()

#file upload
st.subheader("Upload PDFs")
uploaded_files = st.file_uploader(
    "Drag and drop PDF files here",
    type=["pdf"],
    accept_multiple_files=True
)

#saves uploaded files to data folder
if uploaded_files:
    for file in uploaded_files:
        file_path = os.path.join(DATA_DIR, file.name)
        with open(file_path, "wb") as f:
            f.write(file.read())
    st.success(" files uploaded successfully")

#task input 
st.subheader("Enter your task")
task = st.text_input(
    "Example: Summarize all PDFs and generate a combined report"
)

#run agent 
if st.button("Run Task"):
    if not uploaded_files:
        st.warning(" please upload at least one pdf")
        st.stop()

    if not task.strip():
        st.warning(" please enter a task description")
        st.stop()

    #for clearing old emmory
    if os.path.exists("memory.json"):
        open("memory.json", "w").write("{}")

    st.info("📋 planning tasks...")
    steps = planner.plan(task)

    progress_bar = st.progress(0)
    status_text = st.empty()

    #execute each planned step
    for i, step in enumerate(steps, 1):
        status_text.text(f"running: {step}")

        if "summarize" in step.lower():
            pdf_name = step.replace("Summarize", "").strip()
            result = executor.summarize_pdf(pdf_name)

        elif "combine" in step.lower():
            result = "all summaries combined into final report."

        else:
            result = "step completed."

        memory.add(step, result)
        progress_bar.progress(int(i / len(steps) * 100))

    #will build raw report for polishing
    raw_report = ""
    for key, value in memory.get_all().items():
        raw_report += f"### {key}\n{value}\n\n"

    st.text(" polishing report with llm...")
    polished_report = executor.polish_report(raw_report)

    #store report in session
    st.session_state.polished_report = polished_report
    st.session_state.files_generated = True

    #exporting files
    pdf_file = "final_polished_report.pdf"
    docx_file = "final_polished_report.docx"
    pptx_file = "final_report.pptx"

    aggregator.export_pdf({"Final Polished Report": polished_report}, pdf_file)
    aggregator.export_docx({"Final Polished Report": polished_report}, docx_file)
    aggregator.export_pptx({"Final Polished Report": polished_report}, pptx_file)

#show report
if st.session_state.polished_report:
    st.subheader("📑 Final Polished Report")
    st.text_area(
        "Generated Report",
        st.session_state.polished_report,
        height=300
    )

#for download buttons
if st.session_state.files_generated:
    for fpath, label, mime in [
        ("final_polished_report.pdf", "⬇ download pdf report", "application/pdf"),
        ("final_polished_report.docx", "⬇ download docx report", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
        ("final_report.pptx", "⬇ download pptx report", "application/vnd.openxmlformats-officedocument.presentationml.presentation")
    ]:
        with open(fpath, "rb") as f:
            st.download_button(label=label, data=f, file_name=fpath, mime=mime)

#email sending 
st.subheader("📧 send report via gmail")

#input sender and receiver emails will be asked
st.session_state.sender_email = st.text_input(
    "your gmail address",
    value=st.session_state.sender_email
)

st.session_state.receiver_email = st.text_input(
    "enter recipient email",
    value=st.session_state.receiver_email
)

if st.button("send email"):
    if not st.session_state.receiver_email.strip() or not st.session_state.sender_email.strip():
        st.warning("please enter both sender and recipient emails")
        st.stop()

    try:
        service = create_service()
        send_email(
            service=service,
            sender=st.session_state.sender_email,
            to=st.session_state.receiver_email,
            subject="AutoDoc AI – Generated Report",
            body_text="Hi,\n\nPlease find attached the latest AutoDoc AI report.\n\nBest regards,\nAutoDoc AI",
            attachments=[
                "final_polished_report.pdf",
                "final_polished_report.docx",
                "final_report.pptx"
            ]
        )
        st.success(f" email sent to {st.session_state.receiver_email}")
    except Exception as e:
        st.error(f" failed to send email: {e}")

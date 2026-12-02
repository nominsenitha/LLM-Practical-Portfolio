
import streamlit as st

from ingest import ingest_pdf, list_documents
from corrective_rag import corrective_rag


st.set_page_config(
    page_title="University AI Assistant — Corrective RAG",
    page_icon="🎓",
    layout="wide"
)


st.title("🎓 University AI Assistant")
st.caption(
    "Corrective RAG Pipeline — "
    "Evidence-Verified Document-Based Knowledge System"
)


# Sidebar: Document management
with st.sidebar:
    st.header("📚 Knowledge Base")

    uploaded_files = st.file_uploader(
        "Upload university PDF documents",
        type=["pdf"],
        accept_multiple_files=True
    )

    if st.button("Process Documents", type="primary"):
        if uploaded_files:
            progress = st.progress(0)

            for i, uploaded_file in enumerate(uploaded_files):
                try:
                    with st.spinner(
                        f"Processing {uploaded_file.name}..."
                    ):
                        message = ingest_pdf(uploaded_file)

                    st.success(message)

                except Exception as e:
                    st.error(
                        f"Failed: {uploaded_file.name} - {e}"
                    )

                progress.progress(
                    (i + 1) / len(uploaded_files)
                )
        else:
            st.warning("Please select PDF files first.")

    st.divider()
    st.subheader("Stored Documents")

    documents = list_documents()

    if documents:
        st.write(f"PDF files: {len(documents)}")

        for doc in documents:
            st.write(f"📄 {doc.name}")
    else:
        st.info("No PDFs stored yet.")


# Chat interface
st.header("💬 Ask the University Assistant")

if "messages" not in st.session_state:
    st.session_state.messages = []


# Display conversation history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message.get("pipeline_info"):
            info = message["pipeline_info"]
            with st.expander("🔍 Pipeline Details"):
                cols = st.columns(3)
                cols[0].metric("Status", info.get("status", "—"))
                cols[1].metric(
                    "Verified",
                    "✅ Yes" if info.get("verified") else "❌ No"
                )
                cols[2].metric(
                    "Retry",
                    "🔄 Yes" if info.get("retry") else "— No"
                )

                if info.get("verification_reason"):
                    st.caption(
                        f"**Verification:** "
                        f"{info['verification_reason']}"
                    )


question = st.chat_input(
    "Ask a question about the university..."
)


if question:
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        with st.spinner(
            "Searching and verifying university documents..."
        ):
            try:
                result = corrective_rag(question)

                st.markdown(result["answer"])

                # Display pipeline status information
                status = result.get("status", "UNKNOWN")
                verified = result.get("verified", False)
                retry = result.get("retry_performed", False)

                status_col, verified_col, retry_col = st.columns(3)

                with status_col:
                    if status == "ANSWER":
                        st.success(f"📋 Status: {status}")
                    else:
                        st.warning(f"📋 Status: {status}")

                with verified_col:
                    if verified:
                        st.success("✅ Evidence Verified")
                    else:
                        st.info("❌ Not Verified")

                with retry_col:
                    if retry:
                        st.info("🔄 Corrective Retry Used")
                    else:
                        st.caption("— No Retry Needed")

                verification_reason = result.get(
                    "verification_reason", ""
                )

                if verification_reason:
                    with st.expander("🔍 Verification Details"):
                        st.write(verification_reason)

                pipeline_info = {
                    "status": status,
                    "verified": verified,
                    "retry": retry,
                    "verification_reason": verification_reason
                }

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": result["answer"],
                    "pipeline_info": pipeline_info
                })

            except Exception as e:
                st.error(f"Error: {e}")

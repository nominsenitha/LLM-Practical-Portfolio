
# PUSL3205 – Lab 06: Building a Tool-Using AI Agent with Ollama

## Project Overview

This project demonstrates the development of a local AI agent using Ollama, Python, SQLite, Retrieval-Augmented Generation (RAG), Google Workspace APIs, Docker, and n8n.

The lab progresses from basic tool calling to persistent memory, document retrieval, calendar integration, and automated workflows.

## Technologies Used

- Python
- Ollama (Local Large Language Model)
- SQLite
- Retrieval-Augmented Generation (RAG)
- Google Calendar API
- Google Sheets API
- Google Docs API
- Gmail API
- n8n
- Docker
- Visual Studio Code
- Git

## Project Structure

```text
Lab-06-AI-Agents/
├── Part_A/
├── Part_B/
├── Part_C/
├── Part_D/
├── Part_E/
│   └── workflows/
│       ├── Calendar Approval Workflow.json
│       ├── University Gmail Assistant.json
│       ├── University Google Docs.json
│       └── University Student Records.json
├── screenshots/
│   ├── Part_A/
│   ├── Part_B/
│   ├── Part_C/
│   ├── Part_D/
│   ├── Part_E/
│   └── Final_Exercise/
├── requirements.txt
├── .gitignore
└── README.md
```

## Part A – Multi-Tool AI Agent

Implemented an Ollama-powered Python agent with the following tools:

1. Calculator
2. Date and time retrieval
3. Notepad integration
4. File searching
5. File creation
6. System information retrieval

The agent selects and executes tools based on user requests.

## Part B – Persistent Memory

Implemented SQLite-based persistent memory for the AI agent.

Features include:

- Saving conversation information
- Retrieving stored information
- Maintaining conversation history
- Remembering information across agent sessions

## Part C – RAG Integration

Extended the agent with Retrieval-Augmented Generation.

Features include:

- Searching indexed documents
- Generating context-aware answers
- Combining retrieval with conversation memory
- Calculator tool integration
- Abstaining when supporting evidence is insufficient

## Part D – Google Calendar Integration

Integrated Google Calendar with Python using Google OAuth authentication.

Features include:

- Reading calendar events
- Checking calendar availability
- Creating calendar events
- Testing calendar access and authorization

OAuth credential files and tokens are excluded from Git using `.gitignore`.

## Part E – Docker, n8n, and Ollama

Integrated local Ollama models with n8n workflows.

Features include:

- AI chat with Ollama
- Conversation memory
- Google Calendar event retrieval
- Human approval before calendar event creation
- Workflow execution through n8n

## Final Exercise – Google Workspace Automation

### Google Sheets

Developed a workflow to retrieve student records, filter by student ID, and update a student's status.

Test case:

- Student ID: S003
- Student Name: John
- Course: Data Science
- Updated Status: Active

### Google Docs

Developed a workflow to create a Google Docs document and insert a sample university assistant report.

Verified that headings, details, and report sections appear on separate lines.

### Gmail

Developed and tested an n8n workflow to create an HTML-formatted Gmail draft.

The test workflow creates a draft only. It does not send an email.

### Calendar Approval Workflow

Implemented a human-in-the-loop approval process.

Workflow logic:

1. Receive a chat message
2. Prepare event details
3. Request human approval
4. Evaluate the approval response
5. Create the event only when approved

Both approved and declined scenarios were tested.

## Running the Project

### Python Setup

Create a virtual environment:

```powershell
python -m venv agent_env
```

Activate it in PowerShell:

```powershell
.\agent_env\Scripts\Activate.ps1
```

Install dependencies when `requirements.txt` is available:

```powershell
pip install -r requirements.txt
```

### Ollama

Install and start Ollama, and download a compatible local model.

Update the Python scripts and n8n Ollama configuration to match the installed model.

### Google Workspace APIs

Configure OAuth credentials in your own Google Cloud project.

Enable the APIs used by the relevant workflows:

- Google Calendar API
- Google Sheets API
- Google Docs API
- Gmail API
- Google Drive API

Do not commit OAuth credentials or authentication tokens.

### n8n Workflows

Import the JSON files from `Part_E/workflows/` into n8n.

After importing:

1. Configure your own Google OAuth credentials.
2. Replace placeholder calendar, document, and spreadsheet IDs.
3. Select the appropriate spreadsheet tabs.
4. Configure the Ollama connection if required.
5. Test each workflow with sample data.

## Security

The repository excludes:

- Google OAuth credentials and tokens
- Python virtual environments
- Local SQLite memory databases
- n8n workflow backups
- Environment variable files
- Local test files

Exported n8n workflows have credential references removed and selected Google resource values replaced with placeholders.

## Testing Evidence

Screenshots are organized under the `screenshots/` directory by lab part.

They demonstrate agent execution, persistent memory, RAG responses, Google Calendar integration, and n8n workflows.

## Conclusion

This lab demonstrates how a locally hosted LLM can be extended using tools, persistent memory, retrieval, external APIs, and workflow automation.

The completed implementation combines Python-based AI agents with n8n-based Google Workspace integrations, including human approval for calendar event creation.

# Multi-Tenant Chatbot System

A scalable "Widget-as-a-Service" chatbot platform featuring a Python FastAPI backend and an embeddable React widget.

## Features
- 🏢 **Multi-Tenancy**: Secure isolation between clients using API Keys and Domain Whitelisting.
- 💬 **Embeddable Widget**: Lightweight JS loader (`loader.js`) that injects a chat iframe into any website.
- 📸 **Screen Capture**: Users can capture their screen context to share with the agent (using `@screen` command or Camera button).
- 📂 **File Context**: Upload PDFs, DOCX, and PPT files; the system automatically extracts text for the agent.
- 🧠 **Context Awareness**: Configurable system prompts and behaviors per application type (e.g., Sales vs Support).

## Project Structure
- `backend/`: FastAPI application, Database (`sqlite`), and File Services.
- `widget/`: React (Vite) Chat UI and the embeddable loader script (`loader.js`).

## Getting Started

### Backend Setup
1. **Navigate to the backend directory**:
   ```bash
   cd backend
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
   *Note: Requires Python 3.9+*

3. **Initialize the Database**:
   ```bash
   python db_helper.py
   ```

4. **Run the Server**:
   ```bash
   python -m uvicorn app.main:app --reload
   ```
   The API will be available at `http://localhost:8000`. Documentation: `http://localhost:8000/docs`.

### Frontend Setup
1. **Navigate to the chat UI directory**:
   ```bash
   cd widget/chat-ui
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Run Development Server**:
   ```bash
   npm run dev
   ```
   The Chat UI will start at `http://localhost:5173`.

## Integration Guide

To add the chatbot to a website, simply include the loader script. In a real deployment, you would host `loader.js` and the React App on a CDN.

```html
<!-- Add this before the closing </body> tag -->
<script 
  src="http://localhost:5173/loader.js" 
  data-api-key="YOUR_TENANT_API_KEY" 
  data-app-type="support">
</script>
```

### Configuration Attributes
- `data-api-key`: **(Required)** The API Key for your tenant (generated via `/tenants/` endpoint).
- `data-app-type`: **(Optional)** The mode of the agent (e.g., `sales`, `support`, `internal`). Defaults to `default`.

## Development Workflows

### Creating a Tenant (for testing)
You can use the provided `verify_backend.py` script or `curl` to create a tenant.

```bash
curl -X POST "http://localhost:8000/tenants/" \
     -H "Content-Type: application/json" \
     -d '{"name": "My Company", "allowed_domains": ["*"]}'
```
This will return a JSON object containing your `api_key`.

### Architecture Notes
- **Security**: The backend checks the `Origin` and `Referer` headers against the Tenant's `allowed_domains` list to prevent unauthorized widget usage.
- **Iframe Isolation**: The widget runs inside an iframe to prevent CSS conflicts with the host site.
- **Inter-Frame Communication**: The `loader.js` (on host) and React App (in iframe) communicate via `postMessage` to handle window resizing and screen capturing safely.

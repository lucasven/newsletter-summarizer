# Newsletter Summarizer

Summarize newsletter emails from your Outlook inbox using OpenRouter's Gemini model.

## Features

- **Web UI** - Streamlit-based interface for browsing and managing newsletters
- **AI Summarization** - Summarize using Google's Gemini 2.0 Flash (via OpenRouter)
- **Smart Tagging** - AI-suggested tags with multi-select filtering
- **Email Fetching** - Fetch newsletters from Outlook via IMAP
- **SQLite Storage** - Persistent local database for emails and summaries
- **CLI Interface** - Command-line tool for batch processing
- **OAuth2 Auth** - Secure authentication for personal Microsoft accounts
- **Cloud Ready** - Deploy to Railway with persistent storage

## Setup

### 1. Install Dependencies

```bash
cd newsletter-summarizer
pip install -e .
```

Or with uv:

```bash
uv pip install -e .
```

### 2. Configure Environment

Copy the example environment file:

```bash
cp .env.example .env
```

### 3. Set Up Authentication

#### Option A: OAuth2 (Recommended)

OAuth2 is the modern, secure way to authenticate with Microsoft accounts. Basic auth is being deprecated for personal accounts.

**Step 1: Register an Azure App**

1. Go to [Azure Portal](https://portal.azure.com)
2. Navigate to **Azure Active Directory** > **App registrations** > **New registration**
3. Fill in the details:
   - **Name**: Newsletter Summarizer (or any name you prefer)
   - **Supported account types**: Select **Personal Microsoft accounts only**
   - **Redirect URI**: Select **Public client/native** and enter `http://localhost`
4. Click **Register**
5. Copy the **Application (client) ID** - you'll need this for your `.env` file

**Step 2: Add API Permissions**

1. In your app registration, go to **API permissions**
2. Click **Add a permission**
3. Select **APIs my organization uses**
4. Search for **Office 365 Exchange Online** and select it
5. Choose **Delegated permissions**
6. Check **IMAP.AccessAsUser.All**
7. Click **Add permissions**

**Step 3: Configure .env**

```env
OPENROUTER_API_KEY=sk-or-v1-xxxxx
OUTLOOK_EMAIL=your_email@outlook.com
OUTLOOK_CLIENT_ID=your-azure-app-client-id
NEWSLETTER_FOLDER=@NewsDev
```

**First Run**

On your first run, the tool will:
1. Open your browser to Microsoft's login page
2. Ask you to sign in and grant permissions
3. Cache the authentication token for future runs

Subsequent runs will use the cached token automatically (no browser needed).

#### Option B: Basic Auth (Legacy)

Basic auth may not work for all personal Microsoft accounts. Only use this if OAuth2 doesn't work for you.

```env
OPENROUTER_API_KEY=sk-or-v1-xxxxx
OUTLOOK_EMAIL=your_email@outlook.com
OUTLOOK_PASSWORD=your_password_or_app_password
NEWSLETTER_FOLDER=@NewsDev
```

If you have two-factor authentication enabled, create an App Password:

1. Go to [Microsoft Account Security](https://account.live.com/proofs/AppPassword)
2. Create a new app password
3. Use this password in your `.env` file

## Usage

### Summarize the Latest Newsletter

```bash
# Using the installed command
summarize-newsletter

# Or run directly
python -m newsletter_summarizer.cli
```

### List Available Folders

```bash
summarize-newsletter --list-folders
```

### Use a Different Folder

```bash
summarize-newsletter --folder "Newsletters"
```

### Print Summary Without Saving

```bash
summarize-newsletter --no-save
```

### Custom Output Directory

```bash
summarize-newsletter --output ~/my-summaries
```

## Output

Summaries are saved as Markdown files in the `summaries/` directory with the format:

```
summaries/
  20241217_143052_Newsletter_Title.md
```

Each file contains:
- Email metadata (subject, sender, date)
- AI-generated summary
- Original content (collapsed)

## Troubleshooting

### OAuth2 Authentication Failed

1. **Check permissions**: Make sure your Azure app has `IMAP.AccessAsUser.All` permission
2. **Account type**: Ensure the app registration supports "Personal Microsoft accounts"
3. **Clear token cache**: If tokens are corrupted, delete the cache:
   ```bash
   rm -rf ~/.newsletter-summarizer
   ```
4. **Re-authenticate**: Run the tool again to trigger a fresh login

### Basic Auth Connection Failed

1. **Check credentials**: Make sure your email and password are correct in `.env`
2. **App Password**: If you have 2FA enabled, you must use an App Password
3. **IMAP enabled**: Ensure IMAP access is enabled in your Outlook settings
4. **Consider OAuth2**: Microsoft is deprecating basic auth; OAuth2 is recommended

### Folder Not Found

Use `--list-folders` to see all available folders:

```bash
summarize-newsletter --list-folders
```

Then update `NEWSLETTER_FOLDER` in your `.env` file with the exact folder name.

### API Errors

- Verify your OpenRouter API key is valid
- Check your OpenRouter account has credits (Gemini 2.0 Flash free tier has limits)

## Token Cache

OAuth2 tokens are cached at `~/.newsletter-summarizer/token_cache.json`. This allows the tool to authenticate silently on subsequent runs.

To force re-authentication, delete this directory:

```bash
rm -rf ~/.newsletter-summarizer
```

## Web Interface

Launch the Streamlit web UI:

```bash
newsletter-ui
```

Or run directly:

```bash
streamlit run newsletter_summarizer/app.py
```

## Railway Deployment

Deploy to [Railway](https://railway.app) for cloud access.

### Prerequisites

1. Railway account
2. Azure app registration with redirect URI updated to your Railway app URL

### Setup Steps

1. Create a new Railway project
2. Connect your GitHub repository
3. Add a volume mounted at `/data` for database persistence
4. Set environment variables in Railway dashboard:
   - `OPENROUTER_API_KEY` - Your OpenRouter API key
   - `OUTLOOK_EMAIL` - Your Outlook email
   - `OUTLOOK_CLIENT_ID` - Your Azure app client ID
   - `DB_PATH=/data/emails.db` - Database location on volume
   - `TOKEN_CACHE_DIR=/data` - Token cache location on volume
5. Deploy

### Azure App Configuration for Railway

Update your Azure app registration redirect URIs to include your Railway app URL:

1. Go to [Azure Portal](https://portal.azure.com) > App registrations > Your app
2. Go to **Authentication** > **Add a platform** > **Web**
3. Add redirect URI: `https://your-app-name.railway.app/`
4. Save changes

## License

MIT

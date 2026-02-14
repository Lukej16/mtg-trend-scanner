# MTG Trend Scanner

A dashboard that scans the web for Magic: The Gathering trends and helps you find the best content ideas for TikTok and YouTube.

## What It Does

- **Reddit Buzz** - Shows trending posts from MTG subreddits (r/magicTCG, r/mtgfinance, r/EDH, etc.)
- **New Cards** - Tracks recently released cards and their prices
- **Price Watch** - Shows the most expensive cards across all formats
- **Top YouTube Content** - Finds the highest-performing MTG videos this week
- **AI Idea Checker** - Ask Claude AI if your content idea is good, and get video suggestions

## Setup (Step by Step)

### Step 1: Install Python

1. Go to https://www.python.org/downloads/
2. Click the big yellow **"Download Python"** button
3. Run the installer
4. **IMPORTANT**: Check the box that says **"Add Python to PATH"** at the bottom of the installer
5. Click "Install Now"

### Step 2: Install Dependencies

1. Open **Command Prompt** (search "cmd" in Windows Start menu)
2. Navigate to this folder:
   ```
   cd C:\Users\lukej\mtg-trend-scanner
   ```
3. Run:
   ```
   pip install -r requirements.txt
   ```

### Step 3: Get Your API Keys

You need up to 3 API keys. The app works partially without them (Scryfall needs no key).

#### Reddit API Key (for trending posts)
1. Go to https://www.reddit.com/prefs/apps
2. Click **"create another app..."** at the bottom
3. Fill in:
   - Name: `MTG Trend Scanner`
   - Select **"script"**
   - Redirect URI: `http://localhost:8080`
4. Click "create app"
5. Copy the **client ID** (under the app name) and **secret**
6. Paste them into `config.py`:
   ```python
   REDDIT_CLIENT_ID = "your_client_id_here"
   REDDIT_CLIENT_SECRET = "your_secret_here"
   ```

#### YouTube API Key (for trending videos)
1. Go to https://console.cloud.google.com
2. Create a new project (or select existing)
3. Go to **APIs & Services > Library**
4. Search for **"YouTube Data API v3"** and enable it
5. Go to **APIs & Services > Credentials**
6. Click **"Create Credentials" > "API Key"**
7. Copy the key and paste into `config.py`:
   ```python
   YOUTUBE_API_KEY = "your_key_here"
   ```

#### Anthropic API Key (for AI idea checker)
1. Go to https://console.anthropic.com
2. Sign up and go to **API Keys**
3. Create a new key
4. Paste into `config.py`:
   ```python
   ANTHROPIC_API_KEY = "your_key_here"
   ```

### Step 4: Run the App

1. Open Command Prompt
2. Navigate to the folder:
   ```
   cd C:\Users\lukej\mtg-trend-scanner
   ```
3. Run:
   ```
   streamlit run app.py
   ```
4. Your browser will open automatically to `http://localhost:8501`

## Troubleshooting

- **"pip is not recognized"** - Python wasn't added to PATH. Reinstall Python and check "Add to PATH"
- **"ModuleNotFoundError"** - Run `pip install -r requirements.txt` again
- **No Reddit/YouTube data showing** - Check that your API keys are correctly pasted in `config.py`
- **App won't load** - Make sure you're in the right folder when running `streamlit run app.py`

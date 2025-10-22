# X Posts API

A FastAPI server that creates engaging X (Twitter) threads from YouTube videos using AI-powered transcript analysis and optional video clips.

## Features

- 🎬 **Fetch YouTube Transcripts** - Extracts transcripts from YouTube videos using the official API
- 🤖 **AI-Generated Posts** - Uses Google Gemini to create compelling, character-limited X posts
- 📝 **Smart Storytelling** - Opens with the climax, then builds context chronologically
- 🎥 **Video Clipping** - Downloads videos and creates clips for each post timestamp
- 🔗 **Thread Management** - Automatically threads posts together on X with optional media
- ⚡ **REST API** - Simple HTTP endpoints for integration

## Architecture

The server is organized into modular components:

- **`main.py`** - FastAPI application and HTTP routes
- **`youtube_service.py`** - YouTube transcript fetching and formatting
- **`posts_generator.py`** - AI-powered post generation using Gemini
- **`video_service.py`** - Video downloading and clip creation
- **`twitter_service.py`** - X/Twitter thread posting with media support

## Setup

### Prerequisites

- Python 3.12+
- [uv](https://github.com/astral-sh/uv) (recommended) or pip

### Installation

1. **Clone the repository** (or set up the project directory)

2. **Install dependencies**:

```bash
uv sync
# or: pip install -r requirements.txt
```

3. **Set up environment variables** - Create a `.env` file:

```env
# Required: Google Gemini API
GEMINI_API_KEY=your_gemini_api_key

# Required: X/Twitter API credentials (only needed if posting to Twitter)
BEARER_TOKEN=your_bearer_token
API_KEY=your_api_key
API_KEY_SECRET=your_api_key_secret
ACCESS_TOKEN=your_access_token
ACCESS_TOKEN_SECRET=your_access_token_secret
```

**Getting API Keys:**

- **Gemini API**: https://aistudio.google.com/app/apikey
- **X/Twitter API**: https://developer.twitter.com/en/portal/dashboard

## Usage

### Start the Server

```bash
python main.py
# or: uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

### API Endpoints

#### Health Check

```bash
curl http://localhost:8000/health
```

#### Generate Posts (No Posting)

Generate X thread posts without posting to Twitter:

```bash
curl -X POST http://localhost:8000/threads/generate-only \
  -H "Content-Type: application/json" \
  -d '{
    "youtube_url": "https://www.youtube.com/watch?v=YOUR_VIDEO_ID",
    "num_posts": 7
  }'
```

#### Create & Post Thread

Generate posts and post them to X:

```bash
curl -X POST http://localhost:8000/threads \
  -H "Content-Type: application/json" \
  -d '{
    "youtube_url": "https://www.youtube.com/watch?v=YOUR_VIDEO_ID",
    "num_posts": 7,
    "post_to_twitter": true
  }'
```

#### Create & Post Thread with Video Clips

Generate posts and post them to X with video clips:

```bash
curl -X POST http://localhost:8000/threads \
  -H "Content-Type: application/json" \
  -d '{
    "youtube_url": "https://www.youtube.com/watch?v=YOUR_VIDEO_ID",
    "num_posts": 7,
    "post_to_twitter": true,
    "create_clips": true
  }'
```

### Response Format

```json
{
  "status": "success",
  "post_contents": [
    "This is the climactic moment 🧵",
    "Here's how we got there...",
    "..."
  ],
  "timestamps": [
    "00:45:30-00:47:15",
    "00:00:00-00:05:20",
    "..."
  ],
  "tweet_ids": ["1234567890", "1234567891", "..."]  // Only if posted to Twitter
}
```

### Request Parameters

- **`youtube_url`** (required, string) - YouTube URL or video ID
- **`num_posts`** (optional, integer, default: 7) - Number of posts in the thread
- **`post_to_twitter`** (optional, boolean, default: false) - Whether to post to X/Twitter
- **`create_clips`** (optional, boolean, default: false) - Whether to download video and create clips for each post

## How It Works

1. **Extract Transcript** - Fetches the video transcript from YouTube
2. **Format Data** - Prepares transcript with precise timestamps
3. **Generate Posts** - Uses Gemini to create engaging, character-limited posts following a climax-first narrative structure
4. **Download Video** - Optionally downloads the YouTube video using yt-dlp (720p quality)
5. **Create Clips** - Optionally creates short video clips for each post based on timestamps using MoviePy
6. **Post Thread** - Optionally posts all posts to X with video media, threading them together
7. **Return Results** - Returns post content, timestamps, and tweet IDs (if posted)

## Key Design Principles

### Minimal & Clear
- No unnecessary abstractions or layers
- Straightforward module structure
- Guard clauses for error handling
- Self-documenting code with clear variable names

### Framework-Agnostic Business Logic
- Core posting logic is independent of HTTP details
- Each module has a single, clear responsibility
- Easy to reuse components in different contexts

### Robust Error Handling
- Validates all required environment variables at startup
- Clear error messages for API failures
- Proper HTTP status codes and error responses

## Limitations & Notes

- Posts are limited to 280 characters (X standard)
- Timestamps are extracted from the video transcript
- Requires valid Gemini API credentials to generate posts
- Twitter posting requires all X API credentials in `.env`
- Uses Gemini 2.5 Pro for post generation

## Example

```python
# Direct Python usage (no HTTP needed)
from youtube_service import get_transcript, format_transcript_for_processing
from posts_generator import generate_x_posts
from twitter_service import create_x_thread

# Fetch and process
transcript = get_transcript("https://youtube.com/watch?v=abc123")
formatted = format_transcript_for_processing(transcript)

# Generate posts
posts = generate_x_posts(formatted, num_posts=7)

# Post to Twitter (optional)
tweet_ids = create_x_thread(posts.post_contents)
```

## License

MIT

## Support

For issues or questions, check:
- [YouTube Transcript API Docs](https://github.com/jdepoix/youtube-transcript-api)
- [Google Gemini API Docs](https://ai.google.dev/)
- [Tweepy Docs](https://docs.tweepy.org/)
- [FastAPI Docs](https://fastapi.tiangolo.com/)

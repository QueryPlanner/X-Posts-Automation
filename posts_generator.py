import os
from google import genai
from google.genai import types
from pydantic import BaseModel, Field


class XThreadPostsOutput(BaseModel):
    """Structure for X thread posts output."""
    post_contents: list[str] = Field(description="List of post texts for the X thread")
    timestamps: list[str] = Field(description="Timestamps in 'HH:MM:SS-HH:MM:SS' format")


def generate_x_posts(
    transcript_lines: list[str],
    num_posts: int = 7,
    api_key: str | None = None
) -> XThreadPostsOutput:
    """
    Generate X thread posts from transcript using Gemini API.
    
    Args:
        transcript_lines: Formatted transcript lines with timestamps
        num_posts: Number of posts to generate (default: 7)
        api_key: Gemini API key (uses GEMINI_API_KEY env var if not provided)
    
    Returns:
        XThreadPostsOutput with post_contents and timestamps
    """
    if not api_key:
        api_key = os.getenv("GEMINI_API_KEY")
    
    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in environment variables")
    
    client = genai.Client(api_key=api_key)
    
    prompt = _build_prompt(transcript_lines, num_posts)
    
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=XThreadPostsOutput,
            thinking_config=types.ThinkingConfig(thinking_budget=0),
        ),
    )
    
    return XThreadPostsOutput.model_validate_json(response.text)


def _build_prompt(transcript_lines: list[str], num_posts: int) -> str:
    """Build the prompt for Gemini to generate X posts."""
    transcript_text = "\n".join(transcript_lines)
    
    return f"""You are an expert journalist with world-class storytelling techniques.

## Core Objective:
Create a {num_posts}-post thread that hooks the reader by presenting the story's climax first, then unfolds the events leading up to it.

## Instructions:

1. **Find the Climax:** Analyze the entire transcript to identify the single most climactic, dramatic, or pivotal moment.

2. **Create Post 1 (The Climax):**
   - Your first post **MUST BE** the content from that climactic moment
   - Use the most impactful quotes or descriptions directly from that section
   - This post acts as the dramatic hook
   - End this post with the thread emoji: 🧵

3. **Create Subsequent Posts (The Buildup):**
   - After the first post, go back to the **beginning** of the transcript
   - Create the remaining posts in chronological order, building toward the climax

## Critical Formatting Requirements:

* **Content-Timestamp Match:** The text of each post must correspond **EXACTLY** to the content within its specified timestamp range
* **Character Limit:** Each post must be under 200 characters
* **Clean Posts:** Do NOT include markdown, hashtags, or visible timestamps *within* the body
* **Timestamp Format:** Place the timestamp range on a new line after each post, using format: `HH:MM:SS-HH:MM:SS`
* **Thread Emoji:** Only the **first post** should end with the 🧵 emoji

## Transcript:

{transcript_text}

Now generate the X thread as a JSON object with:
- "post_contents": array of post texts
- "timestamps": array of timestamp ranges

Make sure both arrays have exactly {num_posts} elements and are aligned in order."""

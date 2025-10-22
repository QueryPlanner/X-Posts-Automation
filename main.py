import os
import tempfile
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

import youtube_service
import posts_generator
import twitter_service
import video_service


# Load environment variables
load_dotenv()


# ============================================================================
# Request/Response Models
# ============================================================================


class ThreadRequest(BaseModel):
    """Request to create and post an X thread from a YouTube video."""
    youtube_url: str
    num_posts: int = 7
    post_to_twitter: bool = False
    create_clips: bool = False


class ThreadResponse(BaseModel):
    """Response containing generated posts and their metadata."""
    status: str
    post_contents: list[str]
    timestamps: list[str]
    tweet_ids: list[str] | None = None


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    message: str


# ============================================================================
# Application Lifecycle
# ============================================================================


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown logic for the application."""
    # Startup: Validate required environment variables
    required_vars = ["GEMINI_API_KEY"]
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    
    if missing_vars:
        print(f"Warning: Missing environment variables: {', '.join(missing_vars)}")
    
    yield
    # Shutdown: Cleanup if needed
    print("Shutting down X Posts API")


# ============================================================================
# Application
# ============================================================================


app = FastAPI(
    title="X Posts API",
    description="Create X threads from YouTube videos using AI",
    version="1.0.0",
    lifespan=lifespan,
)


# ============================================================================
# Routes
# ============================================================================


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Check if the API is running."""
    return HealthResponse(
        status="healthy",
        message="X Posts API is running",
    )


@app.post("/threads", response_model=ThreadResponse)
async def create_thread(request: ThreadRequest):
    """
    Create an X thread from a YouTube video.
    
    Steps:
    1. Fetch transcript from YouTube
    2. Format transcript with timestamps
    3. Generate X posts using Gemini AI
    4. Optionally download video and create clips
    5. Optionally post to Twitter with clips
    """
    temp_dir = None
    video_file = None
    clip_files = None
    
    try:
        # Step 1: Fetch transcript
        transcript_data = youtube_service.get_transcript(request.youtube_url)
        
        # Step 2: Format transcript
        formatted_lines = youtube_service.format_transcript_for_processing(
            transcript_data
        )
        
        # Step 3: Generate posts
        posts_output = posts_generator.generate_x_posts(
            formatted_lines,
            num_posts=request.num_posts,
        )
        
        # Step 4: Download video and create clips (optional)
        if request.create_clips or request.post_to_twitter:
            temp_dir = tempfile.mkdtemp()
            
            # Download video
            video_file = video_service.download_youtube_video(
                request.youtube_url,
                output_dir=temp_dir
            )
            
            # Create clips if requested
            if request.create_clips:
                clip_files = video_service.create_video_clips(
                    video_file,
                    posts_output.timestamps,
                    output_dir=temp_dir
                )
        
        # Step 5: Post to Twitter (optional)
        tweet_ids = None
        if request.post_to_twitter:
            tweet_ids = twitter_service.create_x_thread(
                posts_output.post_contents,
                video_paths=clip_files  # Pass clips if available
            )
        
        return ThreadResponse(
            status="success",
            post_contents=posts_output.post_contents,
            timestamps=posts_output.timestamps,
            tweet_ids=tweet_ids,
        )
    
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create thread: {str(error)}",
        ) from error
    finally:
        # Cleanup temporary files
        if temp_dir and os.path.exists(temp_dir):
            try:
                import shutil
                shutil.rmtree(temp_dir)
            except Exception as error:
                print(f"Warning: Could not cleanup temp directory: {error}")


@app.post("/threads/generate-only", response_model=ThreadResponse)
async def generate_posts_only(request: ThreadRequest):
    """
    Generate X thread posts without posting to Twitter.
    
    Same as /threads endpoint but always sets post_to_twitter=False.
    """
    request.post_to_twitter = False
    return await create_thread(request)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
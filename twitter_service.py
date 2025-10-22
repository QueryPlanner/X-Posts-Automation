import os
import tweepy


def create_x_thread(post_texts: list[str], video_paths: list[str] | None = None) -> list[str]:
    """
    Post a thread of X posts with optional video media and return the tweet IDs.
    
    Args:
        post_texts: List of text content for each post in the thread
        video_paths: Optional list of video file paths (one per post)
    
    Returns:
        List of created tweet IDs
    
    Raises:
        ValueError: If required environment variables or posts are missing
    """
    if not post_texts:
        raise ValueError("No posts to create")
    
    if video_paths and len(video_paths) != len(post_texts):
        raise ValueError(
            f"Video paths count ({len(video_paths)}) must match posts count ({len(post_texts)})"
        )
    
    # Load Twitter credentials
    bearer_token = os.getenv("BEARER_TOKEN")
    api_key = os.getenv("API_KEY")
    api_secret = os.getenv("API_KEY_SECRET")
    access_token = os.getenv("ACCESS_TOKEN")
    access_token_secret = os.getenv("ACCESS_TOKEN_SECRET")
    
    # Validate all credentials are present
    credentials_map = {
        "BEARER_TOKEN": bearer_token,
        "API_KEY": api_key,
        "API_KEY_SECRET": api_secret,
        "ACCESS_TOKEN": access_token,
        "ACCESS_TOKEN_SECRET": access_token_secret,
    }
    
    missing_creds = [name for name, value in credentials_map.items() if not value]
    if missing_creds:
        raise ValueError(f"Missing credentials: {', '.join(missing_creds)}")
    
    # Initialize Tweepy client for v2 API (tweets)
    client = tweepy.Client(
        bearer_token=bearer_token,
        consumer_key=api_key,
        consumer_secret=api_secret,
        access_token=access_token,
        access_token_secret=access_token_secret,
        wait_on_rate_limit=True,
    )
    
    # Initialize auth for v1.1 API (media upload)
    auth = tweepy.OAuth1UserHandler(
        consumer_key=api_key,
        consumer_secret=api_secret,
        access_token=access_token,
        access_token_secret=access_token_secret
    )
    api = tweepy.API(auth)
    
    tweet_ids = []
    previous_tweet_id = None
    
    for i, post_text in enumerate(post_texts):
        if len(post_text) > 280:
            raise ValueError(
                f"Post exceeds 280 characters: {len(post_text)} chars"
            )
        
        # Handle media if provided
        media_ids = []
        if video_paths and i < len(video_paths):
            video_path = video_paths[i]
            if video_path and os.path.exists(video_path):
                try:
                    media = api.media_upload(filename=video_path, media_category='tweet_video')
                    media_ids = [media.media_id]
                except Exception as error:
                    raise ValueError(
                        f"Failed to upload video {video_path}: {str(error)}"
                    ) from error
        
        # Create tweet with or without media
        try:
            tweet_response = client.create_tweet(
                text=post_text,
                media_ids=media_ids if media_ids else None,
                in_reply_to_tweet_id=previous_tweet_id,
            )
            
            tweet_id = tweet_response.data["id"]
            tweet_ids.append(tweet_id)
            previous_tweet_id = tweet_id
        except Exception as error:
            raise ValueError(f"Failed to create tweet: {str(error)}") from error
    
    return tweet_ids


def get_tweet_link(tweet_id: str, username: str = "YourHandle") -> str:
    """Generate a shareable link for a tweet."""
    return f"https://x.com/{username}/status/{tweet_id}"

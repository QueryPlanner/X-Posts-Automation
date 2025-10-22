import os
import tempfile
from pathlib import Path
import yt_dlp
from moviepy.video.io.VideoFileClip import VideoFileClip


def _time_to_seconds(time_str: str) -> float:
    """Convert HH:MM:SS format to seconds."""
    parts = time_str.strip().split(":")
    parts = [float(p) for p in parts]
    
    if len(parts) == 3:
        return parts[0] * 3600 + parts[1] * 60 + parts[2]
    elif len(parts) == 2:
        return parts[0] * 60 + parts[1]
    elif len(parts) == 1:
        return parts[0]
    else:
        raise ValueError(f"Invalid time format: {time_str}")


def download_youtube_video(youtube_url: str, output_dir: str = ".") -> str:
    """
    Download a YouTube video to disk.
    
    Args:
        youtube_url: YouTube video URL
        output_dir: Directory to save the video
    
    Returns:
        Path to the downloaded video file
    """
    output_path = os.path.join(output_dir, "downloaded_video.%(ext)s")
    
    ydl_opts = {
        "format": "bestvideo[height=720]+bestaudio/best[height=720]",
        "outtmpl": output_path,
        "merge_output_format": "mp4",
        "quiet": True,
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        result = ydl.extract_info(youtube_url, download=True)
        downloaded_filename = ydl.prepare_filename(result)
        # Normalize to .mp4 in case it's .webm or .mkv
        downloaded_filename = downloaded_filename.replace(".webm", ".mp4").replace(".mkv", ".mp4")
    
    return downloaded_filename


def create_video_clips(
    video_path: str,
    timestamps: list[str],
    output_dir: str = "."
) -> list[str]:
    """
    Create video clips from a video based on timestamp ranges.
    
    Args:
        video_path: Path to the input video file
        timestamps: List of timestamp strings in 'HH:MM:SS-HH:MM:SS' format
        output_dir: Directory to save the clips
    
    Returns:
        List of paths to created clip files
    """
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Video file not found: {video_path}")
    
    video = VideoFileClip(video_path)
    output_clips = []
    
    for i, timestamp_range in enumerate(timestamps, start=1):
        try:
            start_str, end_str = timestamp_range.split("-")
            start_seconds = _time_to_seconds(start_str.strip())
            end_seconds = _time_to_seconds(end_str.strip())
            
            # Create subclip
            subclip = video.subclip(start_seconds, end_seconds)
            output_path = os.path.join(output_dir, f"clip_{i}.mp4")
            
            # Write the clip (suppress output)
            subclip.write_videofile(
                output_path,
                codec="libx264",
                audio_codec="aac",
                verbose=False,
                logger=None
            )
            output_clips.append(output_path)
        except Exception as error:
            raise ValueError(
                f"Failed to create clip {i} for timestamp {timestamp_range}: {str(error)}"
            ) from error
    
    video.close()
    return output_clips


def cleanup_video_files(file_paths: list[str]) -> None:
    """Delete video files from disk."""
    for file_path in file_paths:
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
        except Exception as error:
            print(f"Warning: Could not delete {file_path}: {error}")


from dataclasses import dataclass


@dataclass
class FormatSpec:
    name: str
    extension: str
    video_codec: str
    audio_codec: str
    container: str
    description: str
    ffmpeg_args: list


FORMAT_SPECS = {
    "mp4": FormatSpec(
        name="MP4 H.264",
        extension=".mp4",
        video_codec="libx264",
        audio_codec="aac",
        container="mp4",
        description="Universal web delivery — YouTube, TikTok, Instagram",
        ffmpeg_args=[
            "-c:v", "libx264",
            "-crf", "18",
            "-preset", "slow",
            "-profile:v", "high",
            "-level", "4.2",
            "-pix_fmt", "yuv420p",
            "-movflags", "+faststart",
            "-c:a", "aac",
            "-b:a", "192k",
            "-ar", "48000",
        ],
    ),
    "mp4_4k": FormatSpec(
        name="MP4 H.264 4K",
        extension=".mp4",
        video_codec="libx264",
        audio_codec="aac",
        container="mp4",
        description="4K delivery for YouTube",
        ffmpeg_args=[
            "-c:v", "libx264",
            "-crf", "16",
            "-preset", "veryslow",
            "-profile:v", "high",
            "-level", "5.2",
            "-pix_fmt", "yuv420p",
            "-movflags", "+faststart",
            "-c:a", "aac",
            "-b:a", "320k",
            "-ar", "48000",
        ],
    ),
    "prores": FormatSpec(
        name="Apple ProRes 422 HQ",
        extension=".mov",
        video_codec="prores_ks",
        audio_codec="pcm_s16le",
        container="mov",
        description="Broadcast/post-production master quality",
        ffmpeg_args=[
            "-c:v", "prores_ks",
            "-profile:v", "3",
            "-vendor", "apl0",
            "-pix_fmt", "yuv422p10le",
            "-c:a", "pcm_s16le",
            "-ar", "48000",
        ],
    ),
    "prores4444": FormatSpec(
        name="Apple ProRes 4444",
        extension=".mov",
        video_codec="prores_ks",
        audio_codec="pcm_s16le",
        container="mov",
        description="Broadcast master with alpha channel",
        ffmpeg_args=[
            "-c:v", "prores_ks",
            "-profile:v", "4",
            "-vendor", "apl0",
            "-pix_fmt", "yuva444p10le",
            "-c:a", "pcm_s16le",
            "-ar", "48000",
        ],
    ),
    "webm": FormatSpec(
        name="WebM VP9",
        extension=".webm",
        video_codec="libvpx-vp9",
        audio_codec="libopus",
        container="webm",
        description="Web-optimized, open format",
        ffmpeg_args=[
            "-c:v", "libvpx-vp9",
            "-crf", "30",
            "-b:v", "0",
            "-deadline", "good",
            "-cpu-used", "2",
            "-pix_fmt", "yuv420p",
            "-c:a", "libopus",
            "-b:a", "128k",
            "-ar", "48000",
        ],
    ),
    "gif": FormatSpec(
        name="Animated GIF",
        extension=".gif",
        video_codec="gif",
        audio_codec="none",
        container="gif",
        description="Social media loops, short animations",
        ffmpeg_args=[
            "-vf", "fps=15,scale=480:-1:flags=lanczos,split[s0][s1];[s0]palettegen[p];[s1][p]paletteuse",
            "-loop", "0",
        ],
    ),
}


def get_format(name: str) -> FormatSpec:
    if name not in FORMAT_SPECS:
        raise ValueError(f"Unknown format '{name}'. Available: {list(FORMAT_SPECS)}")
    return FORMAT_SPECS[name]

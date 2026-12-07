import os
import asyncio
import json
from google import genai
import edge_tts
from moviepy.editor import ColorClip, TextClip, CompositeVideoClip, AudioFileClip
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

# 1. AI se Roman Urdu Idea aur Script Generate Karna
def generate_script():
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    prompt = """
    You are creating a 45-second YouTube Short for the channel 'Creating Project Lab' (Tagline: Banao. Seekho. Share karo.).
    Write a practical AI or coding tip in natural Roman Urdu (easy Pakistani/Hindi conversational style).
    Return ONLY valid JSON with these exact keys:
    {
      "title": "Catchy Roman Urdu title under 60 chars #Shorts",
      "description": "Short Roman Urdu description with 3 hashtags",
      "script": "Spoken narration for 40-45 seconds in clear Urdu/Roman Urdu",
      "headline": "Short 4-5 word hook text for screen"
    }
    """
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config={"response_mime_type": "application/json"},
    )
    return json.loads(response.text)

# 2. Free Urdu Voiceover Generate Karna (Edge-TTS)
async def generate_voiceover(script_text, output_audio="voice.mp3"):
    # Pakistani Urdu Male Voice: ur-PK-AsadNeural (Female ke liye: ur-PK-UzmaNeural)
    communicate = edge_tts.Communicate(script_text, "ur-PK-AsadNeural")
    await communicate.save(output_audio)

# 3. Dark Teal Short Video Banana (1080x1920)
def create_video(headline, audio_path="voice.mp3", output_video="final_short.mp4"):
    audio = AudioFileClip(audio_path)
    duration = audio.duration

    # Channel theme jaisa Dark Teal background (#0F2E36)
    bg = ColorClip(size=(1080, 1920), color=(15, 46, 54), duration=duration)

    txt = TextClip(
        headline,
        fontsize=70,
        color="white",
        size=(900, None),
        method="caption",
    ).set_position("center").set_duration(duration)

    video = CompositeVideoClip([bg, txt]).set_audio(audio)
    video.write_videofile(output_video, fps=24, codec="libx264", audio_codec="aac")

# 4. YouTube par Upload Karna
def upload_to_youtube(video_path, title, description):
    creds = Credentials(
        token=None,
        refresh_token=os.environ["YT_REFRESH_TOKEN"],
        token_uri="https://oauth2.googleapis.com/token",
        client_id=os.environ["YT_CLIENT_ID"],
        client_secret=os.environ["YT_CLIENT_SECRET"],
    )
    youtube = build("youtube", "v3", credentials=creds)

    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": ["AI", "Roman Urdu", "Creating Project Lab", "Shorts"],
            "categoryId": "28",  # Science & Technology
        },
        "status": {
            "privacyStatus": "private"  # Check karne ke baad 'public' kar dein
        },
    }

    media = MediaFileUpload(video_path, chunksize=-1, resumable=True)
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
    response = request.execute()
    print("Uploaded Video ID:", response["id"])

def main():
    print("Step 1: Script ban rahi hai...")
    data = generate_script()

    print("Step 2: Voiceover ban raha hai...")
    asyncio.run(generate_voiceover(data["script"]))

    print("Step 3: Video render ho rahi hai...")
    create_video(data["headline"])

    print("Step 4: YouTube par upload ho rahi hai...")
    upload_to_youtube("final_short.mp4", data["title"], data["description"])

if __name__ == "__main__":
    main()
from flask import Flask, render_template, request
from utils import extract_video_id, fetch_video_details

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    video_info = None
    error = None

    if request.method == "POST":
      video_input = request.form.get("video_input", "").strip()
      video_id = extract_video_id(video_input)

      if not video_id:
          error = "Invalid YouTube URL or Video ID."
      else:
          video_info = fetch_video_details(video_id)
          if not video_info:
            error = "Unable to fetch video details. Check the video ID or API key."

    return render_template("index.html", video_info=video_info, error=error)


if __name__ == "__main__":
    app.run(debug=True)

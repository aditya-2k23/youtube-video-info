from flask import Flask, render_template, request
from utils import extract_video_id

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
          # Temporary placeholder; we will add real API here later
          video_info = {
              "title": "Video ID detected successfully",
              "channel": f"Extracted ID: {video_id}",
              "publish_date": "N/A",
              "views": "N/A",
              "description": "Next step: fetch real info using API.",
              "tags": []
          }

    return render_template("index.html", video_info=video_info, error=error)


if __name__ == "__main__":
    app.run(debug=True)

from flask import Flask, render_template, request

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    video_info = None
    error = None

    if request.method == "POST":
        video_input = request.form.get("video_input", "").strip()
        if not video_input:
            error = "Please enter a YouTube video URL or ID."
        else:
            video_info = {
                "title": "Sample Video Title",
                "channel": "Sample Channel",
                "publish_date": "2024-01-01",
                "views": "12345",
                "description": "This is just a placeholder description.",
                "tags": ["sample", "placeholder", "demo"]
            }

    return render_template("index.html", video_info=video_info, error=error)


if __name__ == "__main__":
    app.run(debug=True)

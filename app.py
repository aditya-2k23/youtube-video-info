from flask import Flask, render_template, request, jsonify
from utils import extract_video_id, fetch_video_details, search_videos, get_search_suggestions

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    video_info = None
    search_results = None
    error = None

    video_input = request.form.get("video_input") or request.args.get("video_input")

    if video_input:
      video_input = video_input.strip()
      video_id = extract_video_id(video_input)

      if video_id:
          video_info = fetch_video_details(video_id)
      
      if not video_info:
          # If not a valid ID or fetch failed, try searching
          search_results = search_videos(video_input)
          if not search_results:
             error = "No videos found for your query."

    return render_template("index.html", video_info=video_info, search_results=search_results, error=error)


@app.route("/api/suggestions")
def suggestions():
    """Return YouTube search suggestions for autocomplete."""
    query = request.args.get("q", "").strip()
    if not query:
        return jsonify([])
    
    suggestions = get_search_suggestions(query)
    return jsonify(suggestions)


if __name__ == "__main__":
    app.run(debug=True)


# 📺 PremiumTube

A comprehensive, lightweight web application built with **Python**, **Flask**, and **Vanilla JavaScript** that leverages the **YouTube Data API v3** to provide detailed video metadata, search capabilities, and trending content.

## 🌟 Introduction

This project was developed as part of the **INT331 - Fundamentals of DevOps** course (CA2). The primary objective is to demonstrate proficiency in:

- **Web Development**: Building a responsive UI with Flask and modern CSS.
- **API Integration**: Implementing the YouTube Data API for real-time data fetching.
- **DevOps Practices**: Utilizing **Git**, **Git Bash**, and **GitHub** for version control, including advanced branching, merging strategies, and merge conflict resolution.
- **Optimization**: Implementing caching mechanisms to manage API quotas effectively.

### 🔑 Key Features

- **Video ID Extraction**: Automatically extracts video IDs from various URL formats (youtu.be, embed, watch?v=).
- **Metadata Insight**: Displays title, channel name, views, publish date, tags, and full description.
- **Smart Search**: Search for videos with real-time autocomplete suggestions.
- **Intelligent Filtering**: Automatically filters out **YouTube Shorts** and non-embeddable videos for a better viewing experience.
- **Trending Feed**: A curated 3x3 grid of trending videos on the home page with a 1-hour caching mechanism.
- **Responsive Design**: Modern glassmorphism UI that works on desktops, tablets, and phones.

## 🛠️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/aditya-2k23/youtube-video-info.git
cd youtube-video-info
```

### 2. Set Up Virtual Environment

```bash
# Create venv
python -m venv venv

# Activate venv (Windows)
.\venv\Scripts\activate

# Activate venv (Mac/Linux)
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the root directory and add your YouTube API Key:

```env
YOUTUBE_API_KEY=your_api_key_here
```

### 5. Run the Application

```bash
python app.py
```

Open your browser and navigate to `http://127.0.0.1:5000`.

## 📸 Screenshots

### Home Page (Trending Grid)

![Home Page Placeholder](https://via.placeholder.com/800x400?text=Home+Page+with+Trending+3x3+Grid)
_The home page displays a curated list of trending videos in a responsive 3x3 grid._

### Search & Suggestions

![Search Placeholder](https://via.placeholder.com/800x400?text=Search+Results+with+Autocomplete)
_Real-time search suggestions help users find content faster._

### Video Details View

![Video Details Placeholder](https://via.placeholder.com/800x400?text=Detailed+Metadata+View)
_Detailed view showing the embedded player and comprehensive metadata._

## 🚀 Challenges Overcome

### 1. API Quota Management

The YouTube Data API has strict daily quotas. To mitigate this, I implemented a **JSON-based caching system** (`trending_cache.json`) for the home page. This reduces redundant API calls by storing trending data for 1 hour.

### 2. Filtering YouTube Shorts

YouTube Shorts often disrupt the layout of embedded players designed for horizontal video. I implemented a duration check using the `contentDetails` part of the API. Any video $\le$ 60 seconds is classified as a Short and filtered out from search/trending results.

### 3. Embeddability Constraints

Many videos on YouTube have embedding disabled by the uploader. To prevent broken players, the application performs a status check on every video before displaying it, ensuring only embeddable content reaches the UI.

### 4. Git Merge Conflicts

As a DevOps assignment, I intentionally created and resolved merge conflicts between feature branches (e.g., `feature/trending-videos` and `feature/layout-fixes`). This helped in mastering `git merge` and manual conflict resolution in VS Code.

## 💻 Commands Used

### Git Commands

```bash
# Initialize repository
git init

# Clone repository
git clone https://github.com/aditya-2k23/youtube-video-info.git

# Check repository status
git status

# Add files to staging area
git add .
git add <file-name>

# Commit changes
git commit -m "Commit message"

# Create a new branch
git branch feature-branch
git checkout -b feature-branch

# Switch branches
git checkout main

# Push changes to remote
git push origin main
git push origin feature-branch

# Pull latest changes
git pull origin main

# Merge branches
git merge feature-branch

# Resolve merge conflicts
git add <resolved-file>
git commit

# View commit history
git log
```

## 🎯 Conclusion

This project successfully bridges the gap between frontend design and backend logic while maintaining a focus on DevOps principles. By handling real-world API constraints and implementing intelligent filtering, **PremiumTube** provides a robust and user-friendly experience for exploring YouTube content.

### 🎓 Learning Outcomes

- Proficient use of Flask for building RESTful web applications.
- Effective management of API keys and environment variables.
- Mastery of Git branching and collaboration workflows.
- Performance optimization through simple yet effective caching.

_Created by Aditya - INT331 Fundamentals of DevOps CA2_

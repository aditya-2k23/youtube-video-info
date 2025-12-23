# 📺 PremiumTube

**[Live Demo](https://youtube-video-info.vercel.app/)**

A comprehensive, lightweight web application built with **Python**, **Flask**, and **Vanilla JavaScript** that leverages the **YouTube Data API v3** to provide detailed video metadata and search capabilities.

## 🌟 Introduction

The primary objective is to demonstrate proficiency in:

- **Web Development**: Building a responsive UI with Flask and modern CSS.
- **API Integration**: Implementing the YouTube Data API for real-time data fetching.
- **DevOps Practices**: Utilizing **Git**, **Git Bash**, and **GitHub** for version control, including advanced branching, merging strategies, and merge conflict resolution.

### 🔑 Key Features

- **Video ID Extraction**: Automatically extracts video IDs from various URL formats (youtu.be, embed, watch?v=).
- **Metadata Insight**: Displays title, channel name, views, publish date, tags, and full description.
- **Smart Search**: Search for videos with real-time autocomplete suggestions.
- **Intelligent Filtering**: Automatically filters out **YouTube Shorts** and non-embeddable videos for a better viewing experience.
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

### Home Page (Welcome Screen)

![Home Page Placeholder](./screenshots/home.png)
_The home page features a modern welcome screen with a pulsing logo and highlights the core features of search and URL fetching._

### Search & Suggestions

![Search Placeholder](./screenshots/search.png)
_Real-time search suggestions help users find content faster._

### Video Details View

![Video Details Placeholder](./screenshots/video.png)
_Detailed view showing the embedded player and comprehensive metadata._

## 🚀 Challenges Overcome

### 1. Filtering YouTube Shorts

YouTube Shorts often disrupt the layout of embedded players designed for horizontal video. I implemented a duration check using the `contentDetails` part of the API. Any video $\le$ 60 seconds is classified as a Short and filtered out from search results.

### 2. Embeddability Constraints

Many videos on YouTube have embedding disabled by the uploader. To prevent broken players, the application performs a status check on every video before displaying it, ensuring only embeddable content reaches the UI.

### 3. Merge Conflicts

Got some merge conflicts while merging different feature branches, resolved them and got hands on practice in handling **merge conflicts** via merge conflict editor in vs-code.

### 4. Maintaining a Clean Commit History

I had to use `git rebase` in order to integrate changes from one branch onto another by moving commits, creating a linear history without merge commits.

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

# Stashing
git stash
git stash pop

# Rebasing
git checkout <feature-branch>
git rebase -i main

# View commit history
git log
```

## 🎯 Conclusion

This project successfully bridges the gap between frontend design and backend logic while maintaining a focus on DevOps principles. By handling real-world API constraints and implementing intelligent filtering, **PremiumTube** provides a robust and user-friendly experience for exploring YouTube content.

### 🎓 Learning Outcomes

- Proficient use of Flask for building RESTful web applications.
- Effective management of API keys and environment variables.
- Mastery of Git branching and collaboration workflows.

_Created by Aditya_

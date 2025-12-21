// Video Player
function playVideo(container, videoId) {
  if (typeof YT === 'undefined' || typeof YT.Player === 'undefined') {
    const origin = window.location.origin;
    container.innerHTML = `<iframe src="https://www.youtube.com/embed/${videoId}?autoplay=1&origin=${origin}" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>`;
    container.style.cursor = 'default';
    return;
  }

  container.innerHTML = '';
  const playerDiv = document.createElement('div');
  container.appendChild(playerDiv);

  new YT.Player(playerDiv, {
    height: '100%',
    width: '100%',
    videoId: videoId,
    playerVars: {
      'autoplay': 1,
      'origin': window.location.origin
    },
    events: {
      'onReady': function (event) {
        event.target.setVolume(50);
      }
    }
  });

  container.style.cursor = 'default';
  container.removeAttribute('onclick');
}

// Search Suggestions
const searchInput = document.getElementById('video_input');
const suggestionsDropdown = document.getElementById('suggestions-dropdown');
let selectedIndex = -1;
let debounceTimer;

if (searchInput && suggestionsDropdown) {
  searchInput.addEventListener('input', function () {
    clearTimeout(debounceTimer);
    const query = this.value.trim();

    if (query.length < 2) {
      hideSuggestions();
      return;
    }

    // Debounce: wait 300ms after user stops typing
    debounceTimer = setTimeout(() => {
      fetchSuggestions(query);
    }, 300);
  });

  searchInput.addEventListener('keydown', function (e) {
    const items = suggestionsDropdown.querySelectorAll('.suggestion-item');

    if (e.key === 'ArrowDown') {
      e.preventDefault();
      selectedIndex = Math.min(selectedIndex + 1, items.length - 1);
      updateSelection(items);
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      selectedIndex = Math.max(selectedIndex - 1, -1);
      updateSelection(items);
    } else if (e.key === 'Enter' && selectedIndex >= 0) {
      e.preventDefault();
      if (items[selectedIndex]) {
        searchInput.value = items[selectedIndex].textContent;
        hideSuggestions();
        searchInput.closest('form').submit();
      }
    } else if (e.key === 'Escape') {
      hideSuggestions();
    }
  });

  searchInput.addEventListener('blur', function () {
    // Delay to allow click on suggestion
    setTimeout(hideSuggestions, 200);
  });

  searchInput.addEventListener('focus', function () {
    if (this.value.trim().length >= 2 && suggestionsDropdown.children.length > 0) {
      suggestionsDropdown.classList.add('active');
    }
  });
}

async function fetchSuggestions(query) {
  try {
    const response = await fetch(`/api/suggestions?q=${encodeURIComponent(query)}`);
    if (!response.ok) return;

    const suggestions = await response.json();
    displaySuggestions(suggestions);
  } catch (error) {
    console.error('Error fetching suggestions:', error);
  }
}

function displaySuggestions(suggestions) {
  if (!suggestions || suggestions.length === 0) {
    hideSuggestions();
    return;
  }

  selectedIndex = -1;
  suggestionsDropdown.innerHTML = suggestions.map((s, i) =>
    `<div class="suggestion-item" data-index="${i}">${escapeHtml(s)}</div>`
  ).join('');

  // Add click handlers
  suggestionsDropdown.querySelectorAll('.suggestion-item').forEach(item => {
    item.addEventListener('mousedown', function (e) {
      e.preventDefault();
      searchInput.value = this.textContent;
      hideSuggestions();
      searchInput.closest('form').submit();
    });
    item.addEventListener('mouseenter', function () {
      selectedIndex = parseInt(this.dataset.index);
      updateSelection(suggestionsDropdown.querySelectorAll('.suggestion-item'));
    });
  });

  suggestionsDropdown.classList.add('active');
}

function updateSelection(items) {
  items.forEach((item, i) => {
    item.classList.toggle('selected', i === selectedIndex);
  });
}

function hideSuggestions() {
  suggestionsDropdown.classList.remove('active');
  selectedIndex = -1;
}

function escapeHtml(text) {
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}

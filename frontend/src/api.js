const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

/**
 * Calls the FastAPI backend's /generate endpoint, which runs the full
 * pipeline (repurpose -> style-match -> calendar) and returns a scheduled
 * list of posts.
 */
export async function generateCalendar({
  sourceText,
  platforms,
  startDate,
  postsPerWeek,
}) {
  const response = await fetch(`${API_BASE_URL}/generate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      source_text: sourceText,
      platforms,
      start_date: startDate,
      posts_per_week: postsPerWeek,
    }),
  });

  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.detail || `Request failed with status ${response.status}`);
  }

  const data = await response.json();
  return data.calendar;
}

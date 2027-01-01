"""Tables of the local database."""
SCHEMA = """
CREATE TABLE IF NOT EXISTS projects(id INTEGER PRIMARY KEY, title TEXT NOT NULL, animal TEXT, location TEXT, language TEXT, status TEXT, stage TEXT, progress REAL DEFAULT 0,
  story TEXT, folder TEXT, error TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS videos(project_id INTEGER, video_id TEXT, title TEXT, channel TEXT, url TEXT, thumbnail_url TEXT, views INTEGER, likes INTEGER, comments INTEGER, published TEXT,
  age_days REAL, subscribers INTEGER, views_per_day REAL, views_per_sub REAL, engagement REAL, relative REAL, query TEXT, source TEXT, thumb_path TEXT, features TEXT, style INTEGER,
  PRIMARY KEY(project_id, video_id));
CREATE TABLE IF NOT EXISTS thumbnails(project_id INTEGER, concept INTEGER, name TEXT, attempt INTEGER, prompt TEXT, negative TEXT, seed INTEGER, backend TEXT, source TEXT, headline TEXT,
  background TEXT, path TEXT, metrics TEXT, scores TEXT, total REAL, problems TEXT, state TEXT, rank INTEGER, created TEXT DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(project_id, concept, attempt));
CREATE TABLE IF NOT EXISTS cache(key TEXT PRIMARY KEY, value TEXT, at REAL);
"""

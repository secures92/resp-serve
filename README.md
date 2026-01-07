# Resp Search API

A Python Flask backend that provides a unified interface for searching academic papers across multiple sources (Arxiv, Semantic Scholar, ACM Digital Library, Google Scholar).

## Prerequisites

- Python 3.8+
- `pip`

## Installation

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. (Optional) Set up environment variables:
   - `SERPAPI_KEY`: Required for Google Scholar search.

## Usage

Start the server:

```bash
python app.py
```

The server runs on `http://localhost:5000` by default.

## API Endpoints

### Health Check

- **URL**: `/health`
- **Method**: `GET`
- **Response**:
  ```json
  {
      "status": "healthy",
      "service": "resp-search-api"
  }
  ```

### Search Papers

- **URL**: `/search`
- **Method**: `POST`
- **Body Parameters**:
  - `query` (string, required): The search term.
  - `source` (string, optional): One of `"all"`, `"arxiv"`, `"semantic_scholar"`, `"acm"`, `"google_scholar"`. Default is `"all"`.
  - `limit` (number, optional): Max number of results. Default is `5`.
  - `min_year` (number, optional): Filter by minimum publication year (supported by Semantic Scholar).
  - `max_year` (number, optional): Filter by maximum publication year (supported by Semantic Scholar).

- **Example Request**:
  ```bash
  curl -X POST http://localhost:5000/search \
       -H "Content-Type: application/json" \
       -d '{"query": "machine learning", "source": "arxiv", "limit": 2}'
  ```

- **Example Response**:
  ```json
  {
      "arxiv": [
          {
              "title": "Paper Title",
              "authors": ["Author One", "Author Two"],
              "year": 2023,
              "link": "http://arxiv.org/abs/..."
          },
          ...
      ]
  }
  ```

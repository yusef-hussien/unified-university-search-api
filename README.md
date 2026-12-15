# Unified University Search API

A lightweight FastAPI gateway that provides **one base URL** for the two existing university student-activities search APIs.

The gateway does not copy datasets or load embedding models. It forwards requests to the existing services and returns their JSON responses.

## Connected services

- **SVU (government university):** https://web-production-45d6482b.up.railway.app
- **SVNU (national university):** https://svnu-semantic-search-api-production.up.railway.app

## Deploy on Railway

1. Create a new Railway project and choose **Deploy from GitHub repo**.
2. Select `yusef-hussien/unified-university-search-api`.
3. Railway detects the `Procfile` and starts the FastAPI app.
4. In the service settings, generate a public domain.
5. Open `https://YOUR-DOMAIN/docs` to view and test the API.

Optional Railway variables (the defaults already point to the current services):

- `SVU_API_URL` = `https://web-production-45d6482b.up.railway.app`
- `SVNU_API_URL` = `https://svnu-semantic-search-api-production.up.railway.app`
- `REQUEST_TIMEOUT` = `120`

## Endpoints

Replace `YOUR-DOMAIN` with the public Railway domain.

### 1. Government university

`POST /svu/search`

```json
{
  "question": "أنشطة كلية الحاسبات والذكاء الاصطناعي",
  "top_k": 5
}
```

### 2. National university

`POST /svnu/search`

```json
{
  "query": "أنشطة كلية الحاسبات والذكاء الاصطناعي",
  "mode": "hybrid",
  "top_k": 5,
  "candidate_k": 20,
  "rrf_k": 60
}
```

Supported SVNU modes: `hybrid`, `keyword`, `vector`, `all`.

### 3. One endpoint for both universities

`POST /search`

For the government university, set `university` to `svu`:

```json
{
  "university": "svu",
  "question": "أنشطة كلية الحاسبات والذكاء الاصطناعي",
  "top_k": 5
}
```

For the national university, set `university` to `svnu`:

```json
{
  "university": "svnu",
  "query": "أنشطة كلية الحاسبات والذكاء الاصطناعي",
  "mode": "hybrid",
  "top_k": 5,
  "candidate_k": 20,
  "rrf_k": 60
}
```

### 4. Health check

`GET /health`

### 5. Interactive API documentation

`GET /docs`

## Notes for the frontend developer

- Use the same base URL for both universities.
- Call `/svu/search` and `/svnu/search` for separate endpoints, or `/search` and pass the `university` field.
- Requests and response JSON are forwarded from the original APIs; the gateway does not transform the search results.
- CORS is enabled for browser-based frontend integration. For production, restrict allowed origins to the frontend domain if needed.

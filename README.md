# video-creation

Video creation built on the [Descript API](https://docs.descriptapi.com/).

## Auth

Descript issues credentials as a **bearer/secret pair**. The auth token is the
two values joined with a colon (verified 2026-06-12):

```
Authorization: Bearer <DX_BEARER>:<DX_SECRET>
```

- Base URL: `https://descriptapi.com/v1`
- Credentials live in `.env` (gitignored). Copy the template:

```bash
cp .env.example .env   # then fill in DX_BEARER / DX_SECRET
```

## Quickstart

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python descript_client.py   # lists projects on the drive
```

## API surface (Descript v1)

All media operations are **async** — they return a `job_id` you poll via
`GET /jobs/{job_id}`.

| Method | Endpoint | Purpose |
|--------|----------|---------|
| `GET`  | `/projects` | List projects on the drive |
| `GET`  | `/projects/{id}` | Project details (media + compositions) |
| `POST` | `/jobs/import/project_media` | Create project / import media from URL or upload |
| `POST` | `/jobs/agent` | Underlord AI — create/edit a project from a prompt |
| `POST` | `/jobs/publish` | Publish a composition → shareable + download URL |
| `GET`  | `/jobs/{id}` | Poll async job status |

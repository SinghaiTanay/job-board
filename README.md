# Jobboard

Anyone can browse and post jobs. Choose **Post a job** to open the submission form at `/jobs/new`, or send a JSON request to `POST /jobs/`. A submitted job appears on the board immediately.

## Deploy to Northflank

1. Commit and push the app to a Git provider, then create a Northflank Cloud **Sandbox** project. Check that the service and database sizes are included before provisioning. [Sandbox pricing](https://northflank.com/pricing)
2. Add a **PostgreSQL** addon in that project. Leave public database access disabled. Create a runtime secret group and alias the addon's standard `POSTGRES_URI` to `DATABASE_URL`. Keep the TLS options from Northflank's connection string. [Connect a PostgreSQL addon](https://northflank.com/docs/v1/application/databases-and-persistence/deploy-databases-on-northflank/deploy-postgresql-on-northflank)
3. Create a **Combined Service** from your repo and branch. Select the root `Dockerfile`, use one instance, and attach the runtime secret group. Expose port `8080` as public HTTP. Northflank provides a public HTTPS URL. Configure an HTTP readiness probe on `/health` at port `8080` to check the database connection. [Deploy from Git](https://northflank.com/docs/v1/application/getting-started/build-and-deploy-your-code)
4. Open the public URL in a private browser window, choose **Post a job**, and submit a test listing. Verify that it appears on the board.

The service creates the `jobs` table on first startup. The SQLite file in the original checkout had zero job listings when the Postgres migration was prepared. If Git still tracks that file, run `git rm --cached -- test.db` before committing to keep the file locally and remove it from future commits.

## Run locally with PostgreSQL

Create a local Postgres database first. From the repo folder in PowerShell, use your local credentials and database name.

```powershell
$env:DATABASE_URL = 'postgresql://USER:PASSWORD@127.0.0.1:5432/jobboard'
uv sync --locked
uv run --locked uvicorn main:app --reload
```

Open `http://127.0.0.1:8000` to browse jobs or submit a listing.

# Student Directory Flask API (Dockerized)

Welcome! If you are new to DevOps, this guide is designed to explain how this project works, what each component does, and how you can run it.

---

## 1. What is DevOps and Docker Compose?
Instead of installing Python, PostgreSQL, and all dependencies directly on your computer (which can conflict with other projects), we use **Docker**.
- **Docker** packages applications into self-contained "Containers".
- **Docker Compose** lets us run multiple containers (like our Flask web app and PostgreSQL database) at the same time using a single configuration file (`docker-compose.yaml`).

---

## 2. Environment Variables Explained
Environment variables are configuration options passed to our applications from the outside. This separates our code from our configuration.

### PostgreSQL Container Env Variables (`db` service)
These tell the official PostgreSQL image how to configure the database:
- `POSTGRES_USER`: The username for the database administrator (default: `postgres`).
- `POSTGRES_PASSWORD`: The password for the database administrator.
- `POSTGRES_DB`: The name of the database that will be created automatically on startup (default: `student_db`).

### Flask Container Env Variables (`web` service)
These are read inside Python to connect to the database:
- `DB_USER`: The username Flask uses to login to PostgreSQL.
- `DB_PASSWORD`: The database password.
- `DB_HOST`: The address of the database service. In Docker Compose, services can find each other by name, so we set this to `db`.
- `DB_PORT`: PostgreSQL port (default: `5432`).
- `DB_NAME`: The database name to connect to (`student_db`).
- `PORT`: The internal port where Flask runs (default: `5000`).

---

## 3. Explaining `app.py` (The Python Backend)
Here is a beginner-friendly explanation of what happens in [app.py](file:///Users/pranay/Ankita/new-simple-flask-app/flask/app.py):

1. **Imports & Setup**: We import Flask (the web framework) and SQLAlchemy (the tool that talks to the database).
2. **Reading Configs**: It reads the database credentials from the Environment Variables described above and creates a connection string (`postgresql://...`).
3. **The Student Model**: We define a Python class `Student` with columns `id`, `name`, and `email`. SQLAlchemy uses this to create the table structure in the database automatically.
4. **Database Initialization (`init_db`)**:
   - When containers start, PostgreSQL might take a few seconds to boot up.
   - We write a loop that attempts to connect to the database. If it fails, it waits 2 seconds and retries up to 5 times.
   - Once connected, it automatically runs `db.create_all()` which creates the `student` table if it doesn't already exist.
5. **API Endpoints**:
   - `POST /save`: Listens for JSON input containing `{ "name": "...", "email": "..." }`. It checks if the email already exists; if not, it saves the student to the database.
   - `GET /get-all`: Queries the database for all student rows and returns them as a JSON list.

---

## 4. Querying PostgreSQL Directly (Manual DB Execution)

If you want to manually log into the PostgreSQL database running inside the container and run SQL queries:

### Step A: Log into the Database Container
Run the following command in your terminal to execute an interactive shell (`psql`) inside the running database container:
```bash
docker exec -it flask_db psql -U postgres -d student_db
```

### Step B: SQL Queries
Once inside the `psql` prompt (it will show `student_db=#`), you can run the following SQL queries (don't forget the semicolon `\q` or `;` at the end of SQL queries):

1. **Create Table Query** (Flask does this automatically, but if you want to run it manually):
   ```sql
   CREATE TABLE IF NOT EXISTS student (
       id SERIAL PRIMARY KEY,
       name VARCHAR(100) NOT NULL,
       email VARCHAR(100) UNIQUE NOT NULL
   );
   ```

2. **Insert Query**:
   ```sql
   INSERT INTO student (name, email) 
   VALUES ('John Doe', 'john@example.com');
   ```

3. **Fetch (Query) Query**:
   - To view all students:
     ```sql
     SELECT * FROM student;
     ```
   - To find a specific student by email:
     ```sql
     SELECT * FROM student WHERE email = 'john@example.com';
     ```

### Step C: Exit the Postgres Shell
Type `\q` and press `Enter` to exit back to your normal terminal.

---

## 5. Interacting with the Flask API (using curl)

You can use `curl` commands in a new terminal window to communicate with your running Flask application.

### A. Save a Student (POST `/save`)
This command sends a `POST` request to the application containing the student's name and email in JSON format.

```bash
curl -X POST http://localhost:5001/save \
  -H "Content-Type: application/json" \
  -d '{"name": "Alice Smith", "email": "alice@example.com"}'
```

**Expected Response:**
```json
{
  "email": "alice@example.com",
  "id": 1,
  "name": "Alice Smith"
}
```

### B. Retrieve All Students (GET `/get-all`)
This command fetches all student records currently stored in the database.

```bash
curl http://localhost:5001/get-all
```

**Expected Response:**
```json
[
  {
    "email": "alice@example.com",
    "id": 1,
    "name": "Alice Smith"
  }
]
```


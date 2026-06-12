# Database Setup Guide for Fitness Tracker API

## PostgreSQL Installation

### Windows

#### Option 1: Using PostgreSQL Installer (Recommended)
1. Download from https://www.postgresql.org/download/windows/
2. Run the installer and follow the wizard
3. Choose a password for the `postgres` user (remember this!)
4. Keep the default port 5432
5. pgAdmin will install automatically

#### Option 2: Using Chocolatey
```bash
choco install postgresql
```

#### Option 3: Using Windows Subsystem for Linux (WSL)
```bash
wsl
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib
sudo service postgresql start
```

### macOS

Using Homebrew:
```bash
brew install postgresql@15
brew services start postgresql@15
createdb fitness_tracker
```

### Linux

Ubuntu/Debian:
```bash
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo -u postgres createdb fitness_tracker
```

## Create Database

### Using pgAdmin (GUI)
1. Open pgAdmin (search in Start menu on Windows)
2. Click "Servers" in left panel
3. Right-click "PostgreSQL 15" (or your version)
4. Select "Connect"
5. Right-click "Databases"
6. Select "Create" → "Database"
7. Name: `fitness_tracker`
8. Click "Save"

### Using Command Line (psql)

#### Windows
```bash
# Open Command Prompt or PowerShell
psql -U postgres

# In psql prompt:
CREATE DATABASE fitness_tracker;

# Verify creation:
\l

# Exit:
\q
```

#### macOS/Linux
```bash
# Using psql directly:
psql -U postgres -c "CREATE DATABASE fitness_tracker;"

# Or interactive:
psql -U postgres
CREATE DATABASE fitness_tracker;
\q
```

## Verify Connection

### Test with Python
```python
import psycopg2

try:
    conn = psycopg2.connect(
        host="localhost",
        database="fitness_tracker",
        user="postgres",
        password="your_password"
    )
    print("✓ Connection successful!")
    conn.close()
except Exception as e:
    print(f"✗ Connection failed: {e}")
```

### Test with psql
```bash
psql -U postgres -d fitness_tracker -c "SELECT version();"
```

## Configure .env File

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` with your database credentials:
   ```env
   DATABASE_URL=postgresql://postgres:your_password@localhost/fitness_tracker
   SECRET_KEY=your-super-secret-key-change-in-production
   ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=30
   DEBUG=True
   ```

## Database Schema

The application creates tables automatically on first run. Tables created:

### users
- Stores user account information
- Columns: id, email, username, full_name, hashed_password, age, weight_kg, height_cm, is_active, created_at, updated_at

### workouts
- Tracks user workout activities
- Columns: id, user_id, exercise_name, duration_minutes, calories_burned, intensity, description, workout_date, created_at, updated_at

### goals
- Stores fitness goals
- Columns: id, user_id, goal_type, target_value, current_value, unit, description, is_completed, target_date, created_at, updated_at

### nutrition_logs
- Logs meals and nutrition entries
- Columns: id, user_id, meal_type, food_item, calories, protein_g, carbs_g, fat_g, quantity, notes, logged_date, created_at, updated_at

## Verify Database Setup

Run the API and check database initialization:

```bash
# Terminal 1: Start the API
python -m uvicorn main:app --reload

# Terminal 2: Check tables
psql -U postgres -d fitness_tracker -c "\dt"
```

You should see output listing the created tables.

## Reset Database (Delete All Data)

⚠️ WARNING: This deletes all data!

### Option 1: Drop and Recreate
```bash
# In Python
python
from database import drop_db, init_db

drop_db()  # Drop all tables
init_db()  # Recreate tables
```

### Option 2: Using psql
```bash
psql -U postgres

DROP DATABASE fitness_tracker;
CREATE DATABASE fitness_tracker;
\q
```

Then restart the API to create tables.

## Backup Database

### Using pg_dump
```bash
# Backup to file
pg_dump -U postgres fitness_tracker > fitness_backup.sql

# Restore from file
psql -U postgres fitness_tracker < fitness_backup.sql
```

## Connection Strings for Different Scenarios

### Local Development
```
postgresql://postgres:password@localhost/fitness_tracker
```

### Remote Server
```
postgresql://user:password@remote.server.com:5432/fitness_tracker
```

### Heroku (Production)
```
postgresql://user:password@ec2-1-2-3-4.compute-1.amazonaws.com:5432/dbname
```

## Performance Optimization

### Enable Connection Pooling (Optional)
For production, consider using pgBouncer:

```bash
# Install pgBouncer
apt-get install pgbouncer  # Ubuntu/Debian

# Or download from https://pgbouncer.github.io/
```

### Add Indexes (Optional)
Improve query performance:

```sql
-- Connect to database
psql -U postgres -d fitness_tracker

-- Add useful indexes
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_workouts_user_id ON workouts(user_id);
CREATE INDEX idx_workouts_date ON workouts(workout_date);
CREATE INDEX idx_goals_user_id ON goals(user_id);
CREATE INDEX idx_nutrition_user_id ON nutrition_logs(user_id);
```

## Troubleshooting

### Error: "connection refused"
- PostgreSQL service not running
- Solution: `brew services start postgresql` (macOS) or `sudo systemctl start postgresql` (Linux)

### Error: "password authentication failed"
- Wrong password in CONNECTION string
- Solution: Reset password with `ALTER USER postgres PASSWORD 'newpassword';`

### Error: "database does not exist"
- Database not created
- Solution: `createdb fitness_tracker`

### Error: "Role does not exist"
- Wrong username in connection string
- Solution: Use `postgres` as default user

## Additional Resources

- PostgreSQL Documentation: https://www.postgresql.org/docs/
- SQLAlchemy Documentation: https://docs.sqlalchemy.org/
- psycopg2 Documentation: https://www.psycopg.org/

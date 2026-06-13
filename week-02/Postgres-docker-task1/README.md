Config (Factor III)

The .env file is used to store sensitive information like database credentials separately from the code. This is important because it improves security and prevents accidental exposure of passwords in the source code or version control systems like Git. It also makes the application flexible, since different environments (development, testing, production) can use different configurations without changing the code.

Backing Services (Factor IV)

The database is treated as a separate service using Docker. This is useful because the application does not depend on a locally installed database. It can be started, stopped, or replaced independently. This makes the system modular and easier to maintain, scale, and deploy.

Dev/Prod Parity (Factor X)

Docker ensures that the development environment is the same as production. Since PostgreSQL runs inside a container, there are no differences between local and server environments. This reduces bugs caused by environment mismatches and makes deployment more reliable.



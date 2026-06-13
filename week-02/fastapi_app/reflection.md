# Short Reflection — Twelve-Factor App Principles

## Factor III: Config
Storing credentials (username, password, database name) directly in code is dangerous because that code often ends up in version control systems like GitHub, making secrets visible to anyone with access to the repository. A `.env` file keeps these values outside the codebase entirely. Each environment — a developer's laptop, a testing server, production — can have its own `.env` with different values, and the code itself never changes. This separation also makes rotating credentials simple: update the `.env` file and restart, no code edit or redeployment needed.

## Factor IV: Backing Services
Treating the PostgreSQL database as a separate, attached service rather than a built-in component means the application does not care *where* the database runs — only *how to reach it* (via the connection URL). This loose coupling has real practical benefits: the database container can be restarted, upgraded, or replaced with a different engine entirely without touching the application code. It also makes scaling easier because each service can be scaled independently. If the database becomes a bottleneck, it can be moved to a managed cloud service simply by changing one environment variable.

## Factor X: Dev/Prod Parity
Docker eliminates the classic "it works on my machine" problem by packaging the runtime environment — the OS libraries, PostgreSQL version, Python version — into a container image that is identical everywhere. A developer running `docker compose up` on a laptop gets the exact same PostgreSQL version and configuration that the production server runs. This reduces the chance of subtle bugs that only appear in production due to environment differences, and it makes onboarding new developers fast because there is nothing to manually install or configure.

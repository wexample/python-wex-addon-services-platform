from __future__ import annotations

from typing import TYPE_CHECKING

from wexample_cli.const.tags import AudienceTag, EffectTag, ScopeTag
from wexample_cli.decorator.as_sudo import as_sudo
from wexample_cli.decorator.command import command
from wexample_wex_core.const.globals import COMMAND_TYPE_SERVICE

from wexample_wex_addon_services_platform.const.tags import DomainTag

if TYPE_CHECKING:
    from wexample_cli.context.execution_context import ExecutionContext
    from wexample_wex_addon_app.service.app_service import AppService

_PSQL = ["psql", "-U", "postgres", "-d", "postgres"]

_DROP_SCHEMA = "drop schema public cascade; create schema public;"
_ENSURE_TRACKING = """
create table if not exists _migrations (
  filename text primary key,
  applied_at timestamptz not null default now()
);
"""


@as_sudo()
@command(
    type=COMMAND_TYPE_SERVICE,
    description="Reset local Supabase: drop schema, re-run all migrations, apply seed",
    tags=[
        DomainTag.DB,
        DomainTag.DB_POSTGRES,
        DomainTag.PLATFORM,
        EffectTag.DESTRUCTIVE,
        EffectTag.WRITE,
        AudienceTag.DANGEROUS,
        ScopeTag.APP,
        ScopeTag.LOCAL,
    ],
)
def supabase__db__reset(
    context: ExecutionContext,
    service: AppService,
) -> None:
    import subprocess

    from wexample_filestate.enum.scopes import Scope
    from wexample_filestate.item.abstract_item_target import AbstractItemTarget
    from wexample_wex_addon_app.app_addon_manager import AppAddonManager

    io = context.io
    app_addon = AppAddonManager.from_kernel(context.kernel)

    migrations_path = service.app_workdir.get_path() / "supabase" / "migrations"
    seed_path = service.app_workdir.get_path() / "supabase" / "seed.sql"

    if not migrations_path.exists():
        io.error(message="supabase/migrations/ not found")
        return

    # Repair PGDATA ownership/mode if something (e.g. `wex own/this`) corrupted
    # it. The app_service.py contribution declares supabase/db/data as
    # 105:106 / 700, which is what postgres in the supabase image expects.
    io.log("Repairing PGDATA permissions…")
    AbstractItemTarget.apply(
        service.app_workdir,
        interactive=False,
        scopes={Scope.PERMISSIONS, Scope.OWNERSHIP},
    )
    # Bounce the DB container so postgres re-opens its files with the freshly
    # corrected ownership (otherwise the running process keeps its FDs).
    container = app_addon.get_service_docker_container_name("supabase_db")
    if container:
        subprocess.run(["docker", "restart", container], check=False)

    # 1. Drop and recreate schema
    io.log("Dropping schema…")
    app_addon.docker_exec("supabase_db", _PSQL + ["-c", _DROP_SCHEMA])

    # 2. Recreate migration tracking table
    app_addon.docker_exec("supabase_db", _PSQL + ["-c", _ENSURE_TRACKING])

    # 3. Apply all migrations in order
    files = sorted(migrations_path.glob("*.sql"))
    for migration in files:
        io.log(f"Applying {migration.name}…")
        app_addon.docker_cp("supabase_db", migration, "/tmp/_migration.sql")
        app_addon.docker_exec("supabase_db", _PSQL + ["-f", "/tmp/_migration.sql"])
        app_addon.docker_exec(
            "supabase_db",
            _PSQL
            + [
                "-c",
                f"insert into _migrations (filename) values ('{migration.name}');",
            ],
        )

    io.success(message=f"{len(files)} migration(s) applied.")

    # 4. Apply seed if present
    if seed_path.exists():
        io.log("Applying seed…")
        app_addon.docker_cp("supabase_db", seed_path, "/tmp/_seed.sql")
        app_addon.docker_exec("supabase_db", _PSQL + ["-f", "/tmp/_seed.sql"])
        io.success(message="Seed applied.")
    else:
        io.log("No seed.sql found, skipping.")

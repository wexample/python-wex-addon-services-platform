from __future__ import annotations

from wexample_wex_addon_app.service.app_service import AppService as BaseAppService


class AppService(BaseAppService):
    def get_workdir_contribution(self, workdir) -> dict:
        from wexample_filestate.const.disk import DiskItemType

        # An entire app is dedicated to running the gitlab-runner container,
        # so the config dir lives at the repo root (no per-service prefix).
        # The container runs as root by default and chmod's its own runtime
        # files, so we don't pin an owner here.
        return {
            "children": [
                {
                    "name": "config",
                    "type": DiskItemType.DIRECTORY,
                    "should_exist": True,
                },
            ]
        }

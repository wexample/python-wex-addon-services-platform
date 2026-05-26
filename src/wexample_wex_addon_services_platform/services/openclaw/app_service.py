from __future__ import annotations

from wexample_wex_addon_app.service.app_service import AppService as BaseAppService


class AppService(BaseAppService):
    def get_workdir_contribution(self, workdir) -> dict:
        from wexample_filestate.const.disk import DiskItemType

        # openclaw container runs as uid 1000 (node user, /home/node/*).
        # openclaw.json itself is created once at service::install time and
        # then owned by the running container (tokens, paired devices,
        # last-good snapshots). Filestate must NOT regenerate it.
        return {
            "children": [
                {
                    "name": "openclaw",
                    "type": DiskItemType.DIRECTORY,
                    "should_exist": True,
                    "mode": {
                        "owner": "1000:1000",
                        "permissions": "750",
                        "recursive": True,
                    },
                    "children": [
                        {
                            "name": ".gitignore",
                            "type": DiskItemType.FILE,
                            "should_exist": True,
                            "should_contain_lines": [
                                "/data/*",
                                "/secrets/",
                            ],
                        },
                        {
                            "name": "data",
                            "type": DiskItemType.DIRECTORY,
                            "should_exist": True,
                        },
                        {
                            "name": "secrets",
                            "type": DiskItemType.DIRECTORY,
                            "should_exist": True,
                        },
                    ],
                },
            ]
        }

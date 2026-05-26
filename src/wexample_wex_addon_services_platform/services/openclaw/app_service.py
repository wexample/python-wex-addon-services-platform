from __future__ import annotations

import json

from wexample_wex_addon_app.service.app_service import AppService as BaseAppService


class AppService(BaseAppService):
    def get_workdir_contribution(self, workdir) -> dict:
        from wexample_filestate.const.disk import DiskItemType

        def _build_openclaw_config(_) -> str:
            config = workdir.get_config_file().read_config()
            try:
                domain = config.search("domain").get_str()
            except Exception:
                domain = None

            allowed_origins = [
                "http://localhost:18789",
                "http://127.0.0.1:18789",
            ]
            if domain:
                allowed_origins += [f"http://{domain}", f"https://{domain}"]

            return (
                json.dumps(
                    {
                        "gateway": {
                            "mode": "local",
                            "controlUi": {"allowedOrigins": allowed_origins},
                            # RFC1918 — covers any docker bridge the wex-proxy
                            # sidecar lands on without hard-coding a CIDR.
                            "trustedProxies": [
                                "10.0.0.0/8",
                                "172.16.0.0/12",
                                "192.168.0.0/16",
                            ],
                        }
                    },
                    indent=2,
                )
                + "\n"
            )

        # openclaw container runs as uid 1000 (node user, /home/node/*)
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
                                "!/data/openclaw.json",
                                "/secrets/",
                            ],
                        },
                        {
                            "name": "data",
                            "type": DiskItemType.DIRECTORY,
                            "should_exist": True,
                            "children": [
                                {
                                    "name": "openclaw.json",
                                    "type": DiskItemType.FILE,
                                    "should_exist": True,
                                    "content": _build_openclaw_config,
                                },
                            ],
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

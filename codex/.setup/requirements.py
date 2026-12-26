from system import Package

DEPENDENCIES = ('node',)
PACKAGES = [Package('codex', npm='@openai/codex', scope='user'),
            Package('codex-acp', npm='@agentclientprotocol/codex-acp', scope='user')] if PLATFORM == 'windows' else []

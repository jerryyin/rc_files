from system import Package

DEPENDENCIES = ('node',)
PACKAGES = [Package('claude', npm='@anthropic-ai/claude-code', scope='user')] if PLATFORM == 'windows' else []

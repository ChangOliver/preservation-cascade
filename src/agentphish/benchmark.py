"""Register AgentPhish task suites with AgentDojo."""

from agentdojo.task_suite import register_suite

from agentphish.suites import ALL_SUITES

benchmark_version = "agentphish"

for task_suite in ALL_SUITES:
    register_suite(task_suite, benchmark_version)

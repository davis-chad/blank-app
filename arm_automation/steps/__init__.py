"""Checklist step implementations.

Each module in this package registers one or more steps via
:func:`arm_automation.step_runner.register_step`.  Importing this
package triggers registration of all bundled steps.
"""

from arm_automation.steps import parse_archive_info  # noqa: F401

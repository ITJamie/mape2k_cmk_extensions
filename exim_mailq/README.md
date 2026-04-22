check_mk plugin to check the exim mailqueue

The client plugin will check the exim mailqueue (length, size, age).

INSTALLATION INSTRUCTIONS

On your check_mk clients:
Install the the check_mk agent plugin under /usr/lib/check_mk/plugins/

On your check server:
<<<<<<< Updated upstream
Install the exim_mailq-x.x.mk package.
=======
Install the `exim_mailq-3.1.0.mkp` package.

This package uses the Checkmk 2.4 addon layout under `cmk_addons/plugins/exim_mailq/` so the agent-based check, rulesets, graphing, and man page are discovered by 2.4 and still remain compatible with 2.3.
>>>>>>> Stashed changes

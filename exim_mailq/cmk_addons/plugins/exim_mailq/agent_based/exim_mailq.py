#!/usr/bin/env python3
# -*- encoding: utf-8; py-indent-offset: 4 -*-

# (c) 2022 Marcel Pennewiss <opensource@pennewiss.de>
# (c) 2025 Erik Stomp <mail@erik-stomp.de> - Updated Plugin to API v2

# This is free software;  you can redistribute it and/or modify it
# under the  terms of the  GNU General Public License  as published by
# the Free Software Foundation in version 2.  This file is distributed
# in the hope that it will be useful, but WITHOUT ANY WARRANTY;  with-
# out even the implied warranty of MERCHANTABILITY  or  FITNESS FOR A
# PARTICULAR PURPOSE. See the GNU General Public License for more de-
# ails.  You should have  received  a copy of the GNU  General Public
# License along with GNU Make; see the file  COPYING.  If  not,  write
# to the Free Software Foundation, Inc., 51 Franklin St,  Fifth Floor,
# Boston, MA 02110-1301 USA.

# <<<exim_mailq>>>
#     2     668     44m     43m  TOTAL
# <<<exim_mailq>>>
#     4   252KB     61m      0m  TOTAL

from typing import Any, Callable, Mapping, Tuple

from cmk.agent_based.v2 import (
    AgentSection,
    CheckPlugin,
    CheckResult,
    DiscoveryResult,
    Metric,
    Result,
    Service,
    State,
    StringTable,
    check_levels,
)
from cmk.agent_based.v2.render import bytes, timespan

_METRIC_SPECS: Mapping[str, Tuple[str, Callable, bool, bool, bool]] = {
    # 'metric': ('Metric Name', renderer, notice_only, Levels are lower levels, Levels are upper levels)
    "length": ("Length", str, False, False, True),
    "size": ("Size", bytes, False, False, True),
    "age_oldest": ("Oldest mail", timespan, False, False, True),
    "age_newest": ("Newest mail", timespan, True, False, False),
}


def _exim_mailq_to_bytes(value: str) -> int | None:
    if not value:
        return None

    if value[-1].isdigit():
        return int(value)

    size, uom = int(value[:-2]), value[-2:].lower()

    if uom == "kb":
        return size * 1024
    if uom == "mb":
        return size * (1024**2)
    if uom == "gb":
        return size * (1024**3)
    return None


def _exim_mailq_to_seconds(value: str) -> int | None:
    if not value:
        return None

    if value[-1].isdigit():
        return int(value)

    time, uom = int(value[:-1]), value[-1:].lower()

    if uom == "m":
        return time * 60
    if uom == "h":
        return time * 60 * 60
    if uom == "d":
        return time * 60 * 60 * 24
    return None


def parse_exim_mailq(string_table: StringTable):
    if not string_table or len(string_table[0]) != 5:
        return {}

    length = int(string_table[0][0])
    size = _exim_mailq_to_bytes(string_table[0][1])
    age_oldest = _exim_mailq_to_seconds(string_table[0][2])
    age_newest = _exim_mailq_to_seconds(string_table[0][3])

    if size is None or age_oldest is None or age_newest is None:
        return {}

    return {
        "length": length,
        "size": size,
        "age_oldest": age_oldest,
        "age_newest": age_newest,
    }


def discover_exim_mailq(section) -> DiscoveryResult:
    yield Service()


def _fixed_levels(levels):
    if levels is None:
        return None

    if isinstance(levels, tuple) and len(levels) == 2 and isinstance(levels[0], str):
        return levels

    return ("fixed", levels)


def check_exim_mailq(params: Mapping[str, Any], section) -> CheckResult:
    if "length" not in section:
        yield Result(
            state=State.UNKNOWN,
            summary="Could not find summarizing line in output",
        )
        return

    for metric, value in section.items():
        spec = _METRIC_SPECS[metric]
        levels = params.get(metric)
        fixed_levels = _fixed_levels(levels)

        yield from check_levels(
            value,
            metric_name=f"exim_mailq_{metric}",
            label=spec[0],
            levels_lower=fixed_levels if spec[3] and levels != (0, 0) else None,
            levels_upper=fixed_levels if spec[4] and levels != (0, 0) else None,
            render_func=spec[1],
            notice_only=spec[2],
            boundaries=(0, None),
        )


agent_section_exim_mailq = AgentSection(
    name="exim_mailq",
    parse_function=parse_exim_mailq,
)

check_plugin_exim_mailq = CheckPlugin(
    name="exim_mailq",
    service_name="exim mail queue content",
    discovery_function=discover_exim_mailq,
    check_function=check_exim_mailq,
    check_default_parameters={
        "length": ("fixed", (5, 10)),
        "size": ("fixed", ((1024**2), 2 * (1024**2))),
        "age_oldest": ("fixed", (3600, 7200)),
    },
    check_ruleset_name="exim_mailq",
)

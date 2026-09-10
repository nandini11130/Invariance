# WMS Unit-of-Measure Specs

Downstream WMS intake (Manhattan/Blue Yonder style) rejects any line where the unit of measure
is a case-pack (`CS`) instead of each-level (`EA`). Bundle SKUs must be exploded to each-level
units using the catalog's case multiplier before re-drive: `quantity_each = quantity_cases *
case_multiplier`. This is the most common cause of `INVALID_UOM` NACKs during high-volume events
like Black Friday, where storefronts submit case-pack quantities by default.

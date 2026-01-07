# Copyright Headers

Standard copyright headers for Engram Framework source files. All source files should include the appropriate header.

## SPDX Identifier

We use [SPDX](https://spdx.dev/) identifiers for machine-readable licence tagging:

```
SPDX-License-Identifier: AGPL-3.0-or-later
```

---

## Python Files

```python
#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2025 Engram Labs UK
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program. If not, see <https://www.gnu.org/licenses/>.
```

---

## Shell Scripts (Bash)

```bash
#!/bin/bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2025 Engram Labs UK
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program. If not, see <https://www.gnu.org/licenses/>.
```

---

## JavaScript / TypeScript

```javascript
// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2025 Engram Labs UK
//
// This program is free software: you can redistribute it and/or modify
// it under the terms of the GNU Affero General Public License as published by
// the Free Software Foundation, either version 3 of the License, or
// (at your option) any later version.
//
// This program is distributed in the hope that it will be useful,
// but WITHOUT ANY WARRANTY; without even the implied warranty of
// MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
// GNU Affero General Public License for more details.
//
// You should have received a copy of the GNU Affero General Public License
// along with this program. If not, see <https://www.gnu.org/licenses/>.
```

---

## HTML

```html
<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Copyright (C) 2025 Engram Labs UK

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU Affero General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
GNU Affero General Public License for more details.

You should have received a copy of the GNU Affero General Public License
along with this program. If not, see <https://www.gnu.org/licenses/>.
-->
```

---

## CSS

```css
/*
 * SPDX-License-Identifier: AGPL-3.0-or-later
 * Copyright (C) 2025 Engram Labs UK
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU Affero General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
 * GNU Affero General Public License for more details.
 *
 * You should have received a copy of the GNU Affero General Public License
 * along with this program. If not, see <https://www.gnu.org/licenses/>.
 */
```

---

## JSON Files

JSON does not support comments. For JSON files:

1. The LICENSE file in the repository root applies
2. No header is required in the JSON file itself
3. If attribution is needed, include in accompanying documentation

---

## Markdown Files

For documentation that is integral to the software (not standalone docs):

```markdown
<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
<!-- Copyright (C) 2025 Engram Labs UK -->
```

Place at the end of the file to avoid disrupting content.

---

## Short Form (Minimum)

When space is constrained, use the minimum SPDX header:

```
# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2025 Engram Labs UK
```

This is acceptable for:
- Configuration files
- Short utility scripts
- Files where the full header would dominate the content

---

## Files That Do NOT Need Headers

- `LICENSE` - already contains the full licence
- `.gitignore`, `.editorconfig` - configuration, not source
- `package.json`, `pyproject.toml` - metadata files
- Test fixtures and sample data
- Third-party vendored code (keep original licence)
- `.engram` files - these are user content, not source code

---

## Updating Copyright Year

When making significant changes to a file, update the year:

```
# Copyright (C) 2025 Engram Labs UK        # Original
# Copyright (C) 2025-2026 Engram Labs UK   # After 2026 changes
```

---

## Related

- `LICENSE` - Full AGPL-3.0 text with Engram Labs copyright
- `docs/legal/terms-of-service.md` - Commercial licensing information

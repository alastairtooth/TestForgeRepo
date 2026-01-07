# Library Health Check

**Generated:** {{date}}
**Total Engrams:** {{total_engrams}}

---

## Schema Issues ({{schema_issues_count}})

<!-- Repeat for each schema issue -->
{{severity_icon}} {{engram_slug}}: {{issue_description}}

---

## Missing Headshots ({{missing_headshots_count}})

<!-- Repeat for each missing headshot -->
- {{engram_slug}}

---

## Nationality Format ({{nationality_issues_count}})

<!-- Repeat for each nationality issue -->
- {{current_value}} -> {{suggested_value}} ({{affected_count}} engram(s))

---

## Organisation Variations ({{org_variations_count}})

<!-- Repeat for each variation -->
- "{{variant}}" - did you mean "{{canonical}}"?

---

## Index Sync

{{sync_status_icon}} {{sync_status_message}}

---

## Archive Status

- {{archived_count}} engrams archived
- {{orphaned_count}} orphaned archives

---

## Summary

| Category | Count | Auto-fixable |
|----------|-------|--------------|
| Schema Issues | {{schema_issues_count}} | {{schema_fixable}} |
| Missing Headshots | {{missing_headshots_count}} | No |
| Nationality Format | {{nationality_issues_count}} | Yes |
| Organisation Variations | {{org_variations_count}} | Yes |
| Index Out of Sync | {{index_issues_count}} | Yes |

**Total Issues:** {{total_issues}}
**Auto-fixable:** {{auto_fixable_count}}

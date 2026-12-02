# Chapter 6.6 — One Native REV15 Catalog for Both MarelliCal Interfaces

## Objective

Eliminate the architectural distinction between a 46-map REV14 base and an eight-map REV15 add-on. Both MarelliCal interfaces now consume one normalized 54-object catalog.

## Why normalization was required

The source REV15 XDF contains useful evidence but is not a perfect application-internal schema. In particular, the stoichiometric AFR constant is represented as an X-axis-only one-cell table, while some signed objects require semantic handling beyond a naive generic importer. Native normalization makes these properties explicit once.

## Result

Classic v1.7.2 uses the 54-object shared catalog as its default map tree. Modern core v0.6.5 generates `REV15_NATIVE[54]` from the same schema and exposes a fail-closed detector adapter.

The application layers therefore no longer need to remember that stoich was the historical 46th-map special case or that REV15 began life as eight appended research definitions.

## Evidence boundary

Native visibility does not elevate research semantics. Objects marked unresolved/provisional remain so. Modern write policy remains conservative, while Classic exposes expert raw access only after warnings for protected/research objects.

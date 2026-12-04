# Documentation and Product Versioning

## Documentation Versions

- `docs-v0.1.0`: the initial documentation/structure baseline.
- `0.2.0-reconstructed`: reconstruction and completion of the documentation content in this package; it remains a Draft.
- Later versions should be created for meaningful changes to requirements, models, or APIs.

## Proposed Versioning Convention

After the software has a deployable release, Semantic Versioning can be used:

- MAJOR: an incompatible change to a public contract/API or product behavior.
- MINOR: a backward-compatible new feature.
- PATCH: a backward-compatible bug fix.

For pre-release documentation, `0.x` versions are more appropriate and indicate that the contract is still evolving.

## Tags

Example:

```bash
git tag docs-v0.2.0
git push origin docs-v0.2.0
```

Create a tag only after the commit is complete and the content has been reviewed. A documentation tag must not replace the runtime version or an actual product release number.

## Changelog

Record every meaningful change in `CHANGELOG.md`: date, version, Added/Changed/Fixed/Removed, and any breaking impact.

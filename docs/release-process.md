# Release procedure

`VERSION` establishes the proposed first semantic version (0.1.0), an unreleased source baseline. There were no GitHub releases or version tags when this convention was introduced.

Original project code and container packaging are MIT-licensed. Third-party dependencies, models, and fonts retain their own terms. The source is public; GHCR package access depends on the package's actual visibility and permissions. Before publication check redistribution rights, privacy, and intended package access.

Update `VERSION` for the intended changes, merge reviewed changes and verify default-branch CI. An intentional, trusted push of the corresponding `vMAJOR.MINOR.PATCH` tag (from main history) validates the version and rejects any existing release, builds the container, verifies the registry digest against the build output, and publishes release notes plus `image-digests.txt` containing the immutable pull reference. Tags and manual branch builds are explicit build triggers; routine PRs and main updates remain path-gated. A manual dispatch against a tag does not publish a versioned image or release.

Never move published release tags or overwrite existing assets. Do not create a tag just to introduce this convention; ordinary commits never create a release.

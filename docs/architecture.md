# How the content importer works

An update should not interrupt access to existing lessons. The importer keeps the active bundle untouched while it prepares and checks its replacement.

- **Stage:** Read the incoming binary stream in chunks and write them to a unique temporary file in the same directory as the active file.
- **Verify:** Calculate SHA-256 as the content arrives and compare it with the digest supplied by a trusted publisher.
- **Flush:** Flush and synchronize the verified file before publication.
- **Publish:** Use `os.replace` to replace the active path in one filesystem operation.

If staging, verification or replacement fails, the importer cleans up the temporary file and keeps the previous bundle. On a filesystem supporting atomic replacement, readers opening the active path after a successful update see the complete new bundle. Existing readers may continue reading the old file where the operating system permits.

Windows can prevent replacement while a reader holds an open handle. The caller can retry once that handle is closed.

The serving layer should expose only the active content path, not temporary staging files. The benchmark uses a local HTTP server to check the active path. Networking, scheduling and Kolibri channel imports are not part of this implementation.

# How the content importer works

The goal is to separate receiving an update from publishing it. Readers continue to access the current bundle while the replacement is being prepared.

- **Stage:** Read the incoming binary stream in chunks and write them to a unique temporary file in the same directory as the active file.
- **Verify:** Calculate SHA-256 as the content arrives and compare it with the digest supplied by a trusted publisher.
- **Flush:** Flush and synchronize the verified file before publication.
- **Publish:** Use `os.replace` to replace the active path in one filesystem operation.

A handled failure removes the staging file and leaves the previous active file in place. On a filesystem that supports atomic replacement, new readers opening the active path after publication see the new complete bundle. Readers that already have the old file open may continue reading it where the operating system permits.

Windows can prevent replacement while a reader holds an open handle. The caller can retry once that handle is closed.

The serving layer should expose only the active content path, not temporary staging files. The benchmark uses a local HTTP server to check the active path. Networking, scheduling and Kolibri channel imports are not part of this implementation.

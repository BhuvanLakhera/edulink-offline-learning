# Continuation architecture

1. An operator provides a binary stream and an expected SHA-256 from a trusted publisher.
2. The installer writes chunks to a unique temporary sibling of the active file. The old file remains readable at its stable path.
3. The installer verifies the complete digest, flushes the payload, and calls `os.replace` on the same filesystem. A recoverable failure removes the staging file.
4. A new reader opening the active path after a successful replacement sees the new complete bundle. A reader that already holds the old file may continue reading it where the OS allows replacement. A Windows handle can prevent replacement. In that case the old path remains available and retry is possible after the handle closes.

The installer assumes a local filesystem that supports atomic replacement. Serve only the intended active path or exclude staging files from the serving layer. The test bench observes the active path using a local HTTP server. The continuation has not been wired into the original networking, scheduler or Kolibri channel import.

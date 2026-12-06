# Continuation architecture

The harness models one offline payload as a file. A local source provides a candidate file and the operator provides its expected SHA-256. The importer streams to a temporary sibling file, verifies the digest, flushes the bytes and atomically replaces the active file. Readers use the stable active path. A failed copy removes the staging file and leaves the previous complete file available.

This is a reconstructed synchronization boundary. Connecting it to Kolibri channel import and validating it on Raspberry Pi hardware are separate integration steps. The original Raspberry Pi configuration and course materials are held outside this workspace.

# EduLink: the original 2025 project

Our goal with EduLink was to bring digital lessons to classrooms where continuous internet access was not practical.

I built the Raspberry Pi learning server, configured the local Wi-Fi network and content synchronization, and integrated Kolibri. Students connect to the Pi over Wi-Fi and open stored lessons in a browser. The server needs internet access to synchronize new material, but not to serve existing lessons.

I used Locust to measure the server's HTTP response times under increasing demand, up to 50 simulated users. This measures server behavior under simulated load; it does not establish physical classroom capacity.

In 2026, I revisited the content-update problem and built a standalone importer that preserves the previous bundle during a failed transfer. This repository contains the new implementation. The original Pi configuration, synchronization code and Locust workload are unavailable here.

[Project overview and prototype photographs](https://bhuvanlakhera.github.io/projects/edulink.html)

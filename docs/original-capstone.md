# EduLink: the original 2025 project

EduLink started as a team capstone exploring access to educational content without continuous internet connectivity.

I built the Raspberry Pi integration for our prototype, including local wireless networking, content synchronization and load testing. We used Kolibri as the learning platform. The Raspberry Pi hosted educational resources, and students could join the local Wi-Fi network and open lessons in a browser. An upstream connection was needed to synchronize updates, not to access content already stored locally.

I used Locust to study how server responsiveness changed as simulated HTTP demand increased, with workloads of up to 50 simulated users. This was a load experiment, not a validation of physical classroom capacity.

The 2026 importer in this repository explores a narrower problem: keeping existing content intact when a replacement fails. The original Pi configuration, synchronization source and Locust workload are not included in this repository; the new importer is a separate implementation.

[Project overview and prototype photographs](https://bhuvanlakhera.github.io/projects/edulink.html)

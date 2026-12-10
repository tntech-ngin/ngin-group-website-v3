---
title: "Vehicular Network Security"
date: 2020-08-01
tags:
  - "Vehicular Networks"
  - "CAN Bus"
  - "NDN"
  - "Cybersecurity"
  - "IoT"
summary: "Securing in-vehicle CAN bus communication and vehicle-to-everything (V2X) networking using NDN's content-centric model."
status: "active"
collaborators:
  - "Colorado State University"
papers:
  - an-argument-for-ndn-bridges-in-hierarchical-in-vehicle-networks
  - securing-automotive-architectures-with-named-data-networking
  - a-name-based-secure-communications-architecture-for-vehicular-networks
  - dynamic-address-validation-array-dava-a-moving-target-defense-protocol
  - in-vehicle-networking-with-ndn
  - demo-in-vehicle-communication-using-named-data-networking
cover: "cover.jpg"
cover_fit: "cover"
cover_credit: "US Department of Transportation, public domain, via Wikimedia Commons"
cover_credit_url: "https://commons.wikimedia.org/wiki/File:ITS_image_V2V_communication_on_freeways_will_help_to_prevent_crashes.jpg"
---

Modern vehicles are increasingly connected — to each other, to roadside infrastructure, and to the cloud — while running hundreds of electronic control units (ECUs) communicating over the Controller Area Network (CAN bus). This creates a large and largely unprotected attack surface: CAN bus has no built-in authentication or encryption, and a compromised ECU can issue commands to brakes, steering, and engine systems.

The NGIN Lab's vehicular security research addresses two complementary problems:

**In-vehicle security:**
- Analyzing CAN bus traffic to detect anomalous or spoofed messages
- Designing moving target defense protocols (DAVA) that randomize CAN IDs to prevent replay attacks
- Using Named Data Networking for secure in-vehicle communication with built-in content authentication

**Vehicle-to-everything (V2X) security:**
- Applying NDN's name-based security model to vehicular networking
- Designing secure mobility planes for V2X communication
- Formal security analysis of vehicular network architectures

This work is done in collaboration with Christos Papadopoulos (CSU), Fadi Mohsen, Usman Rauf, and Micah Jones.

**Publications:**

- Micah Jones, Fadi Mohsen, Usman Rauf, Christos Papadopoulos, and Susmit Shannigrahi. ["From Entry Point to Impact: A Survey of In-Vehicle Cybersecurity Threats, Mitigations, and Open Research Directions."](/news/news-2026-vehcom-survey/) *Vehicular Communications*, 2026.

**Code:** [github.com/tntech-ngin](https://github.com/tntech-ngin)

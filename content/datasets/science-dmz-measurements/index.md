---
title: "Science DMZ Network Measurement Dataset"
description: "Ping, traceroute, iPerf3 and data transfer measurements comparing a Science DMZ with a campus network, 2023-2024. From the NGIN Lab, on GitHub."
summary: "Latency, route and throughput measurements comparing a Science DMZ with a general-purpose campus network, 2023-2024."
date: 2026-12-08
weight: 2
---

Active measurements comparing a [Science DMZ](/project/science-dmz/) with a general-purpose campus network at Tennessee Tech. The data supports a study of latency, jitter, routes and throughput on the two networks.

## How to get the data

The measurement scripts and results are in the [dmz-measurements repository](https://github.com/tntech-ngin/dmz-measurements) on GitHub.

For questions about the data, email [sshannigrahi@tntech.edu](mailto:sshannigrahi@tntech.edu?subject=Science%20DMZ%20dataset).

## Cite this paper

Publications that use this data should cite:

> E. Mutter and S. Shannigrahi, "Science DMZ Networks: How Different Are They Really?," in *2024 IEEE 49th Conference on Local Computer Networks (LCN)*, 2024, pp. 1-9. [doi:10.1109/LCN60385.2024.10639626](https://doi.org/10.1109/LCN60385.2024.10639626) ([preprint](https://arxiv.org/abs/2407.01822))

```bibtex
@inproceedings{mutter2024sciencedmz,
  author    = {Mutter, Emily and Shannigrahi, Susmit},
  title     = {Science {DMZ} Networks: How Different Are They Really?},
  booktitle = {2024 IEEE 49th Conference on Local Computer Networks (LCN)},
  year      = {2024},
  pages     = {1--9},
  publisher = {IEEE},
  doi       = {10.1109/LCN60385.2024.10639626}
}
```

## About the dataset

| | |
|---|---|
| Measurement period | June 2023 to March 2024 |
| Vantage points | Campus network host, Science DMZ data transfer node and perfSONAR host, Google Cloud virtual machines |
| Ping | Round-trip time and TTL per packet (JSON) |
| Traceroute | Hop-by-hop routes (JSON) |
| Throughput | iPerf3 results (JSON) |
| Data transfers | Round-trip time and inter-packet delay from file downloads (spreadsheets) |
| License | MIT |

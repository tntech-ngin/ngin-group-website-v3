---
title: "NDN Traffic Traces Dataset"
description: "Real Named Data Networking (NDN) traffic traces from the NDN testbed, 2023-2026. pcapng packet captures, available on request from the NGIN Lab."
date: 2026-12-08
weight: 1
summary: "Real Named Data Networking traffic from the NDN testbed, 2023-2026. pcapng packet captures, 149.6 GB."
---

Real Named Data Networking (NDN) traffic, captured daily on routers of the global [NDN testbed](https://named-data.net/ndn-testbed/) since April 2023. The dataset holds `pcapng` packet traces from universities and research labs in the United States, Brazil, Europe, India and Japan.

## How to get the traces

**Email [sshannigrahi@tntech.edu](mailto:sshannigrahi@tntech.edu?subject=NDN%20traffic%20trace%20request) with the dates and nodes you need.**

The [file list](https://github.com/tntech-ngin/ndn-traffic-traces/blob/main/FILE_LIST.csv) shows every available file with its date, node, size and SHA-256 checksum.

## Cite this paper

Publications that use these traces should cite:

> S. Timilsina, D. Pesavento, J. Shi, S. Shannigrahi, and L. Benmohamed, "Capture and Analysis of Traffic Traces on a Wide-Area NDN Testbed," in *Proceedings of the 10th ACM Conference on Information-Centric Networking (ICN '23)*, 2023, pp. 101-108. [doi:10.1145/3623565.3623707](https://doi.org/10.1145/3623565.3623707)

```bibtex
@inproceedings{timilsina2023ndntraces,
  author    = {Timilsina, Sankalpa and Pesavento, Davide and Shi, Junxiao
               and Shannigrahi, Susmit and Benmohamed, Lotfi},
  title     = {Capture and Analysis of Traffic Traces on a Wide-Area {NDN} Testbed},
  booktitle = {Proceedings of the 10th ACM Conference on Information-Centric Networking},
  year      = {2023},
  pages     = {101--108},
  publisher = {Association for Computing Machinery},
  doi       = {10.1145/3623565.3623707}
}
```

## About the dataset

| | |
|---|---|
| Capture period | 2023-04-19 to 2026-12-08 (file list as of 2026-12-08) |
| Files | 20,123 (149.6 GB compressed) |
| Format | pcapng, compressed with Zstandard |
| Capture tool | [ndntdump](https://github.com/usnistgov/ndntdump) |
| Capture setup | [Configuration files](https://github.com/tntech-ngin/ndn-traffic-capture-scripts) |
| License | [ODC-By 1.0](https://opendatacommons.org/licenses/by/1.0/) |

## Capture sites

- **United States:** University of California, Los Angeles; Washington University in St. Louis; University of Arizona; University of Memphis; Northeastern University
- **Brazil:** Federal University of Bahia
- **Europe:** Athens University of Economics and Business; University of Minho; Universidad Rey Juan Carlos; Delft University of Technology; TNO; Queen's University Belfast; University of Bern; University of Padua; Afa Systems
- **Asia:** IIIT Hyderabad; Waseda University; Osaka University

Not every site covers the whole period. The [node table](https://github.com/tntech-ngin/ndn-traffic-traces#capture-nodes) gives the dates for each.

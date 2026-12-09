# CV

Every push to `master` rebuilds the PDF at <https://tntech-ngin.net/cv/susmit-shannigrahi-cv.pdf>.
Build it locally with `make cv`.

| CV section | Edit |
|---|---|
| Publications | `bibliography/susmit_cv.bib` (CV-only choices: `data/cv.yaml`) |
| Grants | `data/grants.yaml` |
| Teaching | `content/teaching.md`, "By semester" list |
| Software projects | `data/software.yaml` |
| Presentations, invited talks | `content/talks/` |
| Service, reviewing, panels, memberships, awards | `content/honors.md` |
| Students | `content/team/` (`years`, `reu`, `previous`) |
| Header, research interests, layout | `cv/susmit_cv.tex` |
| Appointments, education, research experience, infrastructure, thesis, press, other activities | the matching `.tex` file in `cv/` |
| Technical reports and extended abstracts | `cv/tech_reports_whitepapers.tex` (new ones in the bibliography are added automatically) |

Course lines must keep this form, or the CV build stops with an error:

    - Fall 2025: CSC4200/5200, "Computer Networking", 35 students, [Website](https://...)

This repository is public. Do not add notes or comments about unfunded proposals or unsubmitted work.

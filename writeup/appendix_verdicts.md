# Appendix — Part 1 verdict table

Evidence for every row comes from `notebooks/part1_evidence.ipynb`. "Ring device" means `A8:20:66:58:8D:41`, the device used on both Thao's and Lan's accounts.

| # | Customer | Verdict | Confidence | Key evidence | Data error? | Changes verdict? |
|---|---|---|---|---|---|---|
| 1 | Thao | Legit | High | Usual device, Ho Chi Minh City, Vietnamese IP | No | — |
| 2 | Thao | Fraud | Medium | Ring device (later used on Lan's account); IP in the `156.33.24x` range of the D.C. transactions; GPS (Hai Phong) and IP disagree | No | — |
| 3 | Thao | Fraud | High | New device `BC:3D…` (reused in #10); White House coordinates; 1,524 km/h from #2 | IP is a network address; White House coordinates (both suspicious) | No |
| 4 | Thao | Fraud | Medium | New device; GPS in Ukraine; IP shared with Minh #15 (weak) | No | — |
| 5 | Thao | Fraud | Medium | New iOS-style device (UUID); White House coordinates; IP in the `156.33.24x` range | White House coordinates (suspicious) | No |
| 6 | Thao | Fraud | Medium | New device; IP close to #4's range | Coordinates in the Pacific Ocean (suspicious) | No: location ignored |
| 7 | Thao | Fraud | Medium | New iOS-style device; luxury vendor; foreign IP | Latitude −92.25 (invalid) | No: verdict holds without GPS |
| 8 | Thao | Fraud | High | Ring device, used between Lan's #19 (20:36) and #20 (20:50) on the same evening | White House coordinates (suspicious) | No |
| 9 | Thao | Can't tell | Low | For: GPS about 1 km from #1 (home). Against: new device, largest amount (5M VND). Speed from #8 does not decide it, because #8 is the fraud | IP `156.33.341.9` (invalid) | **Yes:** without the IP, evidence is split |
| 10 | Thao | Fraud | High | Same device as #3; IP in the `156.33.24x` range; GPS in Melbourne | No | — |
| 11 | Minh | Legit | High | Usual device, Ho Chi Minh City, Vietnamese IP | No | — |
| 12 | Minh | Legit | High | Usual device; 91 km/h from #11; company VPN IP; airport vendor | No | — |
| 13 | Minh | Legit | High | Usual device; 509 km/h from #12 (one flight); same VPN IP as #12 | No | — |
| 14 | Minh | Legit | High | Usual device, Ho Chi Minh City, Vietnamese IP | No | — |
| 15 | Minh | Legit | Medium | Usual device, home location, small amount. Only flag: IP shared with Thao #4, two days earlier (weak) | No | — |
| 16 | Lan | Legit | High | Usual device, Hanoi, Vietnamese IP | No | — |
| 17 | Lan | Fraud | High | Ring device; first of three small Steam charges (card test) | White House coordinates (suspicious) | No |
| 18 | Lan | Fraud | High | Ring device; card test, 2 minutes after #17 | White House coordinates (suspicious) | No |
| 19 | Lan | Fraud | High | Ring device; card test, 3 minutes after #18 | White House coordinates (suspicious) | No |
| 20 | Lan | Fraud | High | Ring device; large charge right after the card test, 8 minutes after the same device was used on Thao's account (#8); disputed by Lan | White House coordinates (suspicious) | No |
| 21 | Lan | Legit | High | Usual device, Hanoi, Vietnamese IP. Impossible travel from #20 (1,169 km/h) is caused by #20 being fraud | No | — |

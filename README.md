# The World Today — Saturday 28 November 2026

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/aurorabelle788/news-image-20261128-v1/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/aurorabelle788/news-image-20261128-v1/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

Sum up 28 November's world news in one image — entry for the
[news-image-20261128 bounty](https://make.fun/bounty/news-image-20261128).

## What it is

`main.py` (Python 3.13, standard library only) draws a dense
newspaper-style front page — masthead, UTC timeline strip, one lead
story and 59 more stories from Saturday 28 November 2026 — and
writes it to `/output/entry.png` (1024x1024, under 1 MiB). It draws
the image pixel by pixel with an embedded 5x7 bitmap font and encodes
the PNG with `zlib` + `struct`: no network, no randomness, no
timestamps, so two runs write byte-identical files.

Every story happened or was first reported on 28 November 2026, with
its source printed directly under it and a CONFIRMED or CLAIM tag on
its fact status. Date-checked against the days around it: stories
first reported on 26–27 November (e.g. the first Pakistani astronaut
aboard Tiangong, the Zelensky BBC interview, the Peru/Ecuador floods)
were left out.

## The 60 stories

Lead: Houthis strike Riyadh airport and refinery — CLAIM — Reuters

1. Myanmar school strike kills 30 — CLAIM — Reuters
2. Israeli strike kills 2 MSF staff in Gaza — CONFIRMED — Al Jazeera
3. EU demands Gaza aid access — CONFIRMED — Al Jazeera
4. Netanyahu offers rotation — CONFIRMED — Reuters
5. Eisenkot offers talks now — CONFIRMED — Al Jazeera
6. Libya ship strike uncoordinated — CONFIRMED — Reuters
7. Russia downs 1,246 drones — CLAIM — Standard Topic
8. Fire near Rostov refinery — CONFIRMED — Kyiv Independent
9. Iran 'used Starlink' vs US — CLAIM — Washington Post
10. Iran 'downs US drone' — CLAIM — Standard Topic
11. Hormuz shut to US ships — CLAIM — Standard Topic
12. Iran warns Iraq over US — CONFIRMED — Reuters
13. Far right eyes Spain power — CONFIRMED — Standard Topic
14. 14 dead on migrant boat — CONFIRMED — Reuters
15. 2 dead, 41 saved off Crete — CONFIRMED — Reuters
16. France marches draw fewer — CONFIRMED — Reuters
17. Students clash in Tirana — CONFIRMED — Reuters
18. Opposition wins Taipei — CONFIRMED — Al Jazeera
19. Nuclear vote in Taiwan — CONFIRMED — Horizon
20. School blast kills 10 — CONFIRMED — BBC
21. 8 die in helicopter crash — CONFIRMED — BBC
22. Opposition TV 'destroyed' — CLAIM — BBC
23. Falklands oil bid rejected — CONFIRMED — BBC
24. Ex-minister held over bank — CONFIRMED — Al Jazeera
25. Albanese arrives in Mexico — CONFIRMED — Reuters
26. Albanese leaves Costa Rica — CONFIRMED — Al Jazeera
27. India-Denmark 5-year plan — CONFIRMED — Standard Topic
28. Seoul eyes Kim China trip — CLAIM — Standard Topic
29. Best week since 2008 — CONFIRMED — Barron's
30. Online sales hit $13.1bn — CONFIRMED — Reuters
31. S&P cuts France outlook — CONFIRMED — S&P Global
32. Silver jumps 10%, gold up — CONFIRMED — Barron's
33. OpenAI countersues Apple — CONFIRMED — BBC
34. SAP weighs 10,000 job cuts — CLAIM — Global Advisors
35. Air Force cloud 'hacked' — CLAIM — France 24
36. Dell up 6.7% on chip pause — CONFIRMED — Yahoo Finance
37. Anthropic holds near $83 — CONFIRMED — Simply Wall St
38. Trump token falls 50% — CONFIRMED — Reuters
39. Norse Atlantic bankrupt — CONFIRMED — Global Advisors
40. Coke HBC seals $2.6bn deal — CONFIRMED — Global Advisors
41. Iowa water has no lead — CONFIRMED — Reuters
42. AI shoppers hunt bargains — CONFIRMED — Reuters
43. DWP confirms cyber attack — CONFIRMED — BBC
44. Camilla praises reading — CONFIRMED — BBC
45. Kate film on cancer fight — CONFIRMED — Reuters
46. 'Poison seller' says sorry — CONFIRMED — BBC
47. Brentford rout Man Utd 4-0 — CONFIRMED — BBC
48. Kabayel keeps WBC belt — CONFIRMED — Reuters
49. Mexico reach World Cup — CONFIRMED — Reuters
50. Qatar GP qualifying done — CONFIRMED — Essentially Sports
51. GB face Spain in Davis Cup — CONFIRMED — Essentially Sports
52. ADHD diagnoses re-assessed — CONFIRMED — BBC
53. Uganda Ebola vaccine trial — CONFIRMED — Al Jazeera
54. Khartoum clean-up starts — CONFIRMED — Al Jazeera
55. Bus crash kills 9 — CONFIRMED — Reuters
56. Jets clip wings at Reagan — CONFIRMED — BBC
57. The AI race to clone GTA 6 — CONFIRMED — BBC
58. Bronson Reed dies aged 38 — CONFIRMED — BBC
59. Indian workers aid Germany — CONFIRMED — DW

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

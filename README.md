# ACARS Message Documentation

Discoveries, documentation, and notes relating to decoding ACARS message text.

[![Contributors](https://img.shields.io/github/contributors/airframesio/acars-decoder-typescript)](https://github.com/airframesio/acars-message-documentation/graphs/contributors)
[![Activity](https://img.shields.io/github/commit-activity/m/airframesio/acars-decoder-typescript)](https://github.com/airframesio/acars-message-documentation/pulse)
[![Discord](https://img.shields.io/discord/1067697487927853077?logo=discord)](https://discord.gg/airframes)

## Purpose

The purpose of this repository is to document the discoveries and notes related to decoding ACARS message text payload in order to better organize and develop the ACARS Decoder libraries. All efforts here will directly benefit the [Airframes ACARS Decoder library](https://github.com/airframesio/acars-decoder-typescript).

## Research

A collaborative effort of analyzing and researching ACARS message algorithms and structures is ongoing. This section serves to link to primary/current initiatives. We welcome Pull Requests for anything ongoing here so that it can eventually be confirmed and moved into the documentation.

Most linked labels have a research page, though some pages have no examples yet. Most descriptions that are not based on a research page come from the [Airframes label list](https://github.com/airframesio/data/blob/master/json/acars/metadata.json). Airlines reuse many labels for their own formats, so a description may not fit every message.

Label | Sublabel | Preambles | Description
----- | -------- | --------- | -----------
[:;](research/colon-semicolon.md) | | | Aircraft Transceiver Frequency Change
[00](research/00.md) | | | Emergency Situation Report
[3\]](research/3-right-bracket.md) | | | Unknown, contains `CHIMES`
[_d](research/_d.md) | | | Transponder Pings / No-Ops
[10](research/10.md)
[11](research/11.md) | | | Lots of formats
[12](research/12.md) | | [N ](research/12/N-space.md)
[13](research/13.md)
[14](research/14.md)
[15](research/15.md)
[16](research/16.md) | | [N ](research/16/N-space.md)
[17](research/17.md)
[18](research/18.md)
[19](research/19.md)
[1A](research/1A.md)
[1B](research/1B.md)
[1C](research/1C.md)
[1D](research/1D.md)
[1E](research/1E.md)
[1G](research/1G.md)
[1L](research/1L.md)
[1M](research/1M.md)
[1P](research/1P.md)
[1X](research/1X.md)
[20](research/20.md) | | [POS](research/20/POS.md)
21
[22](research/22.md)
23
24
25
26
27
28
2A
2B
2C
2D
2E
2F
[2L](research/2L.md) | | [DAT](research/2L/DAT-Jetstar.md) | Used by Jetstar AU for OOOI
2P
2T
2Z
[30](research/30.md) | | [/EA](research/30/forward-slash-EA.md)
31
[32](research/32.md)
33
34
35
36
[37](research/37.md)
38
39
3A
3B
3C
3E
3F
3J
3L
3M
3N
3P
3S
4~
[40](research/40.md)| | | Ground to Air, Request for Clearance via Free Text w ATC, OPS and administrative msg/requests from ground, weather info.
41 | | | Flow Message
42
43
44 | | | OOOI + Positions
45
46 | | | Pilot Report
47 | | | 747-400 Airway Position Downlink
48 | | | Miscellaneous Messages
49 | | | Status Reports
[4A](research/4A.md) | | | Door events, flight segment transitions and other formats
4C
4E
4H
[4J](research/4J.md)| | | Position and weather
4K
[4L](research/4L.md) | | | Engine start times
4M | | | Cargo Information
[4N](research/4N.md) | | | Position, with origin and destination
[4P](research/4P.md) | | | Unknown
4Q | | | Departure Format
4R | | | Off / Air Canada-specific Message Format
4S | | | Weather Report
[4T](research/4T.md) | | | Aircraft status, including OOOI
4X | | | Air Canada Frequency List
4Y
4Z
52 | | | Ground UTC Request/Response
58 | | | Aircraft Tracking Control
5D | | | ATIS Request
5P | | | Temporary Suspension of ACARS
[5U](research/5U.md) | | | Weather Request
5V | | | VDL Switch Advisory
5Y | | | ETA Revision / Diversion
[5Z](research/5Z.md) | | [/](research/5Z/forward-slash.md) | Airline Designated Downlink
[80](research/80.md) | | | Airline Defined, including position, OFF and in-range reports
81 | | | Airline Defined
82 | | | Airline Defined
[83](research/83.md) | | | Airline Defined, including position and ETA reports
84 | | | Airline Defined
85 | | | Airline Defined
86 | | | Airline Defined
87 | | | Airline Defined
88 | | | Airline Defined
8A | | | Airline Defined / SAS Out Report
8D | | | Airline Defined / SAS In Report
8E | | | Airline Defined / SAS Out/Return In Report
8S
8X | | | Uplink ATIS Information
99 | | | Emergency Situation Report
A0
[A1](research/A1.md)
[A2](research/A2.md)
[A3](research/A3.md)
[A4](research/A4.md)
A6
A9
AA
[B0](research/B0.md) | | | ATS Facilities Notification (AFN) Logon
[B1](research/B1.md) | | | Oceanic Clearance Request
[B2](research/B2.md) | | | Oceanic Clearance Acknowledgement
[B3](research/B3.md) | | | Departure Clearance Request
[B4](research/B4.md) | | | Departure Clearance Readback
[B5](research/B5.md)
[B6](research/B6.md) | | [/](research/B6/forward-slash.md)
[B9](research/B9.md) | | [/](research/B9/forward-slash.md)
[BA](research/BA.md)
BB | | | Terminal Weather Information for Pilots
[C1](research/C1.md) | | | Cockpit Printer Message, including fuel requests and loadsheets
CA | | | Cockpit Printer Message
[H1](research/H1.md) | [DF](research/H1/Sublabel_DF.md), [M1](research/H1/Sublabel_M1.md) | [#CFB](research/H1/CFB.md), [#CFB.01](research/H1/CFB/CFB.01.md), [#DFB](research/H1/DFB.md), [#EFB](research/H1/EFB.md), [#RTE](research/H1/RTE), [FPN](research/H1/FPN.md), [POS](research/H1/POS.md), [PRG](research/H1/PRG.md), [Qantas various](research/H1/Qantas.md) | Message to/from Terminal
[H2](research/H2.md) | | | Meteorological Report
[HX](research/HX.md) | | | Undelivered Uplink Report
[MA](research/MA.md) | | | Media Advisories (appears to be MIAM focused)
[Q0](research/Q0.md) | | | ACARS Link Test
[Q2](research/Q2.md) | | | ETA Report
Q3 | | | Clock Update Advisory
Q5 | | | Unable to Deliver Uplink Messages
Q6 | | | Voice-to-Data Changeover Advisory
Q7 | | | Delay Message
QA | | | OUT Fuel Report
QC | | | ON Report
QD | | | IN Fuel Report
QE | | | OUT Fuel/Destination Report
[QF](research/QF.md) | | | OFF Destination Report
QP | | | OUT Report
[QQ](research/QQ.md) | | | OFF Report
QR | | | ON Report
QS | | | IN Report
QX | | | Intercept / Unable to Process
[RA](research/RA.md) | | | Command/Response, including free text from dispatch and weather
[RB](research/RB.md) | | | Command/Response
RF
[SA](research/SA.md) | | | Media Advisory
SQ | | | Squitters / Transponder Pings
VA
X1

## Documentation

We will compile and create actual documentation as we confirm our research results.

PENDING...

## Contributors

Name | Description
---- | -----------
[Kevin Elliott](https://github.com/kevinelliott) | Primary Airframes contributor
[Frank Vance / fvance](https://github.com/fvance) | Multiple label research contributions
[Andy / andermatt64](https://github.com/andermatt64) | Multiple label research contributions
[Thomas / period](https://github.com/period) | Multiple label research contributions
[Michael Johnson / johnsom](https://github.com/johnsom) | Multiple label research contributions
[Chris Globe / RadarController](https://github.com/RadarController) | Multiple label research contributions
[rpatel3001](https://github.com/rpatel3001) | Multiple label research contributions
[SoTi-AF](https://github.com/SoTi-AF) | Multiple label research contributions
[makrsmark](https://github.com/makrsmark) | H1 flight plan research
[bosshardhans](https://github.com/bosshardhans) | H1 and H2 research
[wookienz](https://github.com/wookienz) | B3, B6 and C1 research
[dziban303](https://github.com/dziban303) | Label 16 and 20 updates
[cortices](https://github.com/cortices) | Jetstar and Qantas message research
[yellingsoftly](https://github.com/yellingsoftly) | Label 40 research
[rfilmyer](https://github.com/rfilmyer) | Label MA example
[fredclausen](https://github.com/fredclausen) | README fixes
[ge0metrix](https://github.com/ge0metrix) | Label updates
Unnamed | Several contributors who wished to be unnamed or I have not yet been granted permission to list here

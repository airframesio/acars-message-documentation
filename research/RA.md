# Label: RA

## Description

Command/Response

## Examples

#### Variation 1
```
QUANPOCF9~1
FROM SMF OPS

ETA 1939
WHEELCHAIRS 1
ELEC CART 0
ICE BAGS 0
UMS 0
GATE  B22
GATE AVAIL AT ARRIVAL  Y
GND PWR  Y
AIR START N
AIR COND  Y
NEXT FLIGHT  2090
NEXT DEST  LAS
GOOD EVENING WELCOME TO
```

```
QUWHQVDUA?1MSG FROM DISP
UA2465-05 KSJC KLAS

EXPECT CONT MDT TB DURGD INTO LAS
ACCORDING TO ANOTHER FLIGHT
I HAVE THAT JUST LEFT LAS

CHIDD J BOMAN
```

#### Variation 2
```
QUHDQITOO.1MSG TO N679SA
THAT IS NOT A PROBLEM. STANDBY AND I'LL CHECK YOUR BURN -- ROYCE BARRON - DISPATCHER
```

```
QUHDQITOO.1MSG TO N679SA
FL 280 IS NOT A PROBLEM FOR THE OZONE COMPLIANCE.

BURN AT FL 280 IS 7100 LBS -- ROYCE BARRON - DISPATCHER
```

```
QUHDQITOO.1MSG TO N679SA
NO. OVER THE ENTIRE FLIGHT PLAN. STANDBY AND I'LL TRY TO GET A BURN FROM YOUR PRESENT POSITION -- ROYCE BARRON - DISPATCHER
```

```
QUWXRITOO.7KSMF ARR ATIS F
KSMF ARR ATIS F
0353Z SMF ATIS INFO F 0353Z. 30010KT 10SM CLR
08/06 A3053 (THREE ZERO FIVE THREE). ILS
AND VISUAL APCHS IN USE LNDG RWYS 34L
AND RIGHT. NOTAMS... TWY YANKEE ONE CLSD
BETW
```

(continued from previous message)
```
EEN YANKEE AND CHARLIE ONE. METERING
IN EFFECT FOR SFO, LAX, SLC, SEA, SAN.
BIRD ACTIVITY VICINITY ARPT. CD IS ON
121.7. ...ADVS YOU HAVE INFO F.9BAC
```

```
QUDPCULUA.1TURB SIGMET
UAL1968-05 KSFO KDEN
YOUR FLIGHT IS WITHIN A
TURBULENCE SIGMET AREA
ID TURB 15421
ISSUED 06 JAN 0211Z
VALID 06 JAN 0211Z
TO 06 JAN 0600Z
SIGMET AREA IS 50NNW
SAC,80ENE AVE,70NE
 BTY,55N F
```

#### Variation 3
```
42 UPLINK.MSG
** NO ACK REQ **

EXCELLENT..THANKS FOR THE REPORT..
NAME: JON GOODMAN
TITLE: DISPATCHER
DESK: 5-0001

ATF
```

#### Variation 4
```
IPATE AN
ARRIVAL DLYS OR SLOW DOWNS..

DAL1774 PDX-LAX 0321Z
REPLAN FROM LMT
ALTN NONE      CI  61
FUEL    TIME/BURN
 BURN    1:14/  7283
 ALTN        /
 RESV     :45/  3632
 CONT     :20/  1385
MIN FUEL
```

```
2Z FL379
LOCATION N3654.6
 W11806.6
```

#### Variation 5

Airport forecasts (TAF) sent to China Southern B-20DM, from [issue #35](https://github.com/airframesio/acars-message-documentation/issues/35). The original line breaks were lost when the message was copied.

```
QUCANXMCZ~1DIS12250815 B-20DM [FT ZGGG] TAF ZGGG 250308Z 2506/2606 16003MPS 8000 SCT030 TX34/2507Z TN27/2522Z TEMPO 2506/2510 TSRA SCT030CB BKN033= [FT ZGKL] TAF AMD ZGKL 250329Z 2506/2606 18003MPS 6000 SCT030 BKN050 TX36/2507Z TN25/2522Z TEMPO 2506/2512 FEW030CB SCT030 BKN046=
```

## Acronyms / Codes

...

## Analysis

Some initial thoughts are that Variations 1 and 2 are detectable via preambles and can then potentially be decoded. However, note that it appears that some messages seem to continue into the next message (and there was no indication that an ACARS Message Number (msgno) was present). This means that significant effort to combine based on tail+flight needs to occur in realtime, which is unlikely to happen.

This label might be too freeform to parse effectively.

### Variation 5

Value | Meaning
----- | -------
`QU` | Message priority code, as in Variations 1 and 2
`CANXMCZ` | Sender address: `CAN` is Guangzhou and `CZ` is China Southern
`~1` | Ends the address, as in Variation 1
`DIS12` | Unknown. Some [3D](3D.md) messages have `DIS01` in the same place.
`250815` | Day and time sent, the 25th at 08:15 UTC
`B-20DM` | Aircraft registration
`[FT ZGGG]` | Start of the forecast for ZGGG (Guangzhou). `FT` is the weather bulletin code for a TAF.
`[FT ZGKL]` | Start of the forecast for ZGKL (Guilin)

The text after each bracketed header is a standard TAF ending in `=`, so it can be split out and passed to a TAF parser. The first one reads:

Value | Meaning
----- | -------
`TAF ZGGG 250308Z` | Forecast for Guangzhou, issued on the 25th at 03:08 UTC
`2506/2606` | Valid from the 25th at 06:00 to the 26th at 06:00 UTC
`16003MPS` | Wind from 160 degrees at 3 m/s
`8000` | Visibility 8,000 m
`SCT030` | Scattered cloud at 3,000 ft
`TX34/2507Z` | High of 34 C on the 25th at 07:00 UTC
`TN27/2522Z` | Low of 27 C on the 25th at 22:00 UTC
`TEMPO 2506/2510 TSRA SCT030CB BKN033` | At times between 06:00 and 10:00 UTC on the 25th: thunderstorms with rain, scattered cumulonimbus at 3,000 ft, broken cloud at 3,300 ft

`TAF AMD` in the second forecast means it is an amended TAF.

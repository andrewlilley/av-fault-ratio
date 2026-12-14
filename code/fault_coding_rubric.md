# Rubric for coding fault from crash narratives

Each record is one crash reported to NHTSA under Standing General Order 2021-01 by the operator of a vehicle
equipped with an automated driving system (ADS). "SV" (subject vehicle) is the ADS vehicle. "CP" (crash partner)
is the other vehicle. The narrative is written by the reporting company. Code only what the narrative describes.
Do not use outside knowledge of the companies. Do not give either party the benefit of the doubt.

For every record give these fields.

## fault  (one letter)

Who made the driving error that started the crash, judged by ordinary rules of the road (right of way, following
distance, lane discipline, signals, safe backing)?

- `H` = the other party. Typical cases: the other vehicle ran into the back of the SV; ran a red light or stop sign;
  turned, changed lanes, merged, drifted or pulled out into the SV's lane or path when the SV had the right of way;
  backed or rolled into the SV; crossed the centre line or drove the wrong way; clipped or sideswiped the SV while
  passing or squeezing by; hit the SV while the SV was lawfully stopped, parked, or yielding; a third vehicle
  crashed first and pushed a vehicle or debris into the SV; an occupant of the other vehicle opened a door into the SV.
- `A` = the SV (the ADS vehicle or whoever was driving it). Typical cases: the SV ran into the back of a vehicle
  ahead; struck a parked, stopped or standing vehicle; turned, changed lanes, merged or pulled out into the path of
  a vehicle that had the right of way; backed or rolled into another vehicle; ran a signal; left its lane; an SV
  passenger opened a door into traffic; the SV moved from a stop into a vehicle that was passing in front of it.
- `B` = both. The narrative describes an error by each side (for example both changed lanes into the same space,
  or the SV proceeded while the other vehicle also failed to yield).
- `U` = cannot tell. The narrative does not say enough to judge who erred (for example "the two vehicles made
  contact" with no account of positions or right of way, or the narrative is redacted or is only an administrative note).

When the SV was stationary and lawfully positioned and the other vehicle drove into it, code `H`. When the SV was
stopped in a place or manner that the narrative itself shows to be improper (for example stopped across a lane it
had no right to block, or stopped in a live lane for no traffic reason and then struck), code `B`. A sudden stop
by the SV for a real hazard, followed by a rear-end hit, is `H`.

## mode  (one word)

Who was driving the SV at the moment of impact?

- `ads` = the automated system was driving at impact (the default when the narrative says autonomous mode, or says nothing).
- `manual` = a human test driver or operator had taken over before impact, or was driving ("manual mode",
  "the operator disengaged and ...", "the safety driver took control"). A disengagement at or after impact is still `ads`.
- `unclear`.

## geometry  (one word)

- `sv_rear_ended` = the other vehicle's front hit the SV's rear while both faced the same way (other vehicle moving forward).
- `sv_rear_ends` = the SV's front hit the rear of the other vehicle (SV moving forward).
- `backing_cp` = the other vehicle was reversing or rolling back when it hit the SV.
- `backing_sv` = the SV was reversing or rolling back when it hit the other vehicle.
- `other` = anything else (side swipes, angle crashes, turning conflicts, head-on, door, secondary impacts).

## sv_moving  (Y or N)

Was the SV moving at the moment of impact, per the narrative? `N` if it was stopped or parked (even briefly, even
if it had been moving just before). `Y` if moving at any speed. Use `U` if the narrative does not say.

## reason  (at most 12 words, no commas)

A short plain reason for the fault code, in your own words, for example `other car ran red light` or
`SV turned left across oncoming car`.


## Crashes with more than two vehicles (`data/multi_vehicle_codes.csv`)

The report form has no field for the number of vehicles or the order of contacts, so both are read
from the narrative.

- A crash involves more than two vehicles when more than two vehicles made contact in the same
  sequence of events. Parked vehicles count. A towed vehicle and the vehicle towing it count as
  one. Vehicles that were nearby but made no contact, a separate earlier crash, and pedestrians,
  animals or fixed objects do not count. The same vehicle striking the automated vehicle twice is
  a two-vehicle crash.
- `first_pair`: the automated vehicle was party to the first contact. Kept in the main sample.
- `later`: the first contact was between two other vehicles, and the automated vehicle was struck
  after it. Dropped from the main sample.
- `later_nocontact`: the first contact was between two other vehicles and the automated vehicle was
  not struck. Dropped from the main sample.
- When two contacts occurred at about the same time, the order given in the narrative is used.

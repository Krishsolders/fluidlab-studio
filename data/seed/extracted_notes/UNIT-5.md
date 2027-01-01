# Extracted Notes: UNIT-5.pdf

- **Pages:** 45 (44 with extractable text)
- **Source Size:** 3,978,513 bytes

## Lecture / Section Headings

- Lecture 19 Evolution of PLC

## Detected Components & Concepts

`relay`, `latching`, `on-delay`, `off-delay`, `retentive`, `ton`, `tof`, `tonr`, `up counter`, `down counter`, `up/down counter`, `plc`, `ladder logic`, `rs latching`, `interlock`

## Multi-Actuator Sequences Detected

- `A+B+A-B-`
- `A+B+B-A-`
- `A+B+B-C+C-A-`

## Key Bullet Points

- What is a PLC ?
- Fluid Power Systems Where is it used ?
- Industrial process control technology.
- Why is it used ?
- To replace relays which are used in switching tasks.
- Mechanical switching and sound
- Increased reliability – designed for
- Limited cycle of operation • Extensive input and output
- Lesser reaction/switching time (20 ms)
- Faster response time
- Efficiency decreases with time
- More flexibility and less wiring –
- Hardwired connections easier and faster to make changes
- Higher cost and rewiring • Lower cost
- Complexity and confusion • Communication capability
- Not versatile • Easier to troubleshoot
- Definition by NEMA (National Electrical Manufacturers Association) PLC
- Expandable Input and Output ports.
- Limited I/O s.
- Developed for dedicated
- Developed for industrial automation equipment – cannot handle severe
- can handle severe conditions like conditions.
- Tedious machine language
- Simple Ladder logic programming. programming.
- Program is accessible to user. • Not accessed by user.

## Page-by-Page Excerpts

- **p.1:** PLC… | What is a PLC ? | Unit_5 Applications of PLC in ➢Industrial grade computer that is capable of being programmed to perform | control functions. | Fluid Power Systems Where is it used ? | Lecture_19_Evolution of PLC
- **p.2:** Relays vs PLC Primary Goal… | Relays Based Control Panel PLC Based Control Panel | R S 6 | Definition of PLC | E H Difference Between PLC and Microcontroller | • Definition by NEMA (National Electrical Manufacturers Association) PLC
- **p.3:** Features of PLC PLC Development | PLC I/O PLC Control Program PLC Communication Module | RS 10 | PLC Development | E H Leading Brands of PLC | 11 12
- **p.4:** Areas of Application
- **p.5:** Parts of a PLC | • Central Processing Unit | Unit_5 Applications of PLC in • Input / Output section | Fluid Power Systems • Power supply | • Programming device | Lecture_20_PLC
- **p.6:** I/O Unit I/O Unit | I/O Module | /O Module
- **p.7:** Input Connections I/O Module | Output Connections | E H Processor
- **p.8:** Processor Mode Programming Devices | 3 modes | • RUN position | • PROG position | • REM position | PLC Programming
- **p.9:** PLC Operation PLC Operation | PLC Operation | E H Scan Cycle and Scan Time
- **p.10:** Timers ON – Delay Timer (TON) | Retentive ON-Delay Timer (TONR) | E H OFF – Delay Timer (TOF)
- **p.11:** Counters UP Counter | Down Counter | E H UP/DOWN Counter
- **p.12:** Interlocks Example of Interlocking – Motor Control | Example of Interlocking – Motor Control | E H Example of Interlocking – Motor Control
- **p.13:** Example of Interlocking – Motor Control Example of Interlocking – Motor Control | Example of Interlocking – Motor Control | E H Example of Interlocking – Motor Control
- **p.14:** Example of Interlocking – Motor Control Example of Interlocking – Motor Control | Case Study – Sequential Switching of Motors H Case Study – Sequential Switching of Motors
- **p.15:** Case Study – Sequential Switching of Motors
- **p.16:** Logic Gates | I1 I2 Q1 | I1 Q2 | I1 Q3 | I1 Q4 | I1 I2 Q5
- **p.17:** On-Delay Timer | T001 | Rem = off | 05:00s+ | T001 Q1 | T001 Q2
- **p.18:** Block Number (Type) Parameter | T001(On-Delay) : Rem = off | 05:00s+
- **p.19:** Retentive On-Delay Timer | I2 T001 | Rem = off | 05:00s+ | T001 Q1 | T001 Q2
- **p.20:** Block Number (Type) Parameter | T001(Retentive On-Delay) : Rem = off | 05:00s+
- **p.21:** I1 Off-Delay Timer | I2 T001 | Rem = off | 05:00s+ | T001 Q1 | T001 Q2
- **p.22:** Block Number (Type) Parameter | T001(Off-Delay) : Rem = off | 05:00s+
- **p.23:** On-Off Delay Timer | T001 | Rem = off | 05:00s+ | 10:00s | T001 Q1
- **p.24:** Block Number (Type) Parameter | T001(On-/Off-Delay) : Rem = off | 05:00s+ | 10:00s
- **p.25:** Counters | I2 C001 | Rem = off | On=4+ | I3 Off=7 | Start=2
- **p.26:** Block Number (Type) Parameter | C001(Up/Down counter) : Rem = off | On=4+ | Off=7 | Start=2
- **p.27:** Universal Start/Stop Handle | I1 I2 Q1
- **p.28:** RS Latching Relay | I2 SF001 | Rem = off | SF001 Q1
- **p.29:** Block Number (Type) Parameter | SF001(Latching Relay) : Rem = off
- **p.30:** Interlock with Inputs | I1 I2 Q1 | I1 I2 Q2
- **p.31:** I1 I3 Q2 M2 Q1 Interlock with Outputs | Q1 T001 | Rem = off | 05:00s+ | I2 I3 Q1 M1 Q2 | Q2 T002
- **p.32:** Block Number (Type) Parameter | T001(Off-Delay) : Rem = off | 05:00s+ | T002(Off-Delay) : Rem = off | 05:00s+
- **p.33:** Continuous Reciprocation of a Double-acting Cylinder | I1 SF001 | Rem = off | SF001 I3 Q1 | SF001 I4 Q2
- **p.34:** Block Number (Type) Parameter | SF001(Latching Relay) : Rem = off
- **p.35:** Continuous Reciprocation - Delayed Retraction | I1 SF001 | Rem = off | SF001 I3 Q1 | SF001 I4 T002 | SF001 T002
- **p.36:** Block Number (Type) Parameter | SF001(Latching Relay) : Rem = off | T002(On-Delay) : Rem = off | 05:00s+
- **p.37:** I1 SF001 | Conitnuous Reciprocation - Counter Control | Rem = off | SF001 I3 Q1 | SF001 I4 Q2 | SF001 C002
- **p.38:** Block Number (Type) Parameter | C002(Up/Down counter) : Rem = off | On=3+ | Off=0 | Start=0 | SF001(Latching Relay) : Rem = off
- **p.39:** A+B+A-B- Simple Sequencing | I2 SF001 | Rem = off | SF001 I5 Q1 | SF001 I4 Q3 | SF001 I6 Q2
- **p.40:** Block Number (Type) Parameter | SF001(Latching Relay) : Rem = off
- **p.41:** I2 SF001 | RS A+B+B-A- Sequencing with one RS Latch | Rem = off | SF001 I3 | SF001 I6 SF002 | Rem = off
- **p.42:** Block Number (Type) Parameter | SF001(Latching Relay) : Rem = off | SF002(Latching Relay) : Rem = off
- **p.43:** A+B+B-C+C-A- Sequencing with RS Latch | I2 SF001 | Rem = off | SF001 I3 | SF001 I6 SF002 | Rem = off
- **p.45:** Block Number (Type) Parameter | SF001(Latching Relay) : Rem = off | SF002(Latching Relay) : Rem = off | SF003(Latching Relay) : Rem = off | SF004(Latching Relay) : Rem = off

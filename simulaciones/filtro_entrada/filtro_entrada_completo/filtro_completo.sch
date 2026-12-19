<QucsStudio Schematic 5.9>
<Properties>
View=-279.773,-208.23,2122.46,971.111,0.629737,243,0
Grid=10,10,1
DataSet=*.dat
DataDisplay=*.dpl
OpenDisplay=3
showFrame=0
FrameText0=Title \n @PATH@@FILE@
FrameText1=Drawn By:
FrameText2=Date: @DATE@
FrameText3=Revision:
</Properties>
<Symbol>
</Symbol>
<Components>
Eqn Eqn1 1 420 -110 0 8 0 "G=dB(S[2,1])="1"RL_in=dB(S[1,1])="1"RL_out=dB(S[2,2])="1"yes"0
.SP SP1 1 40 -110 0 9 0 "lin"1"435.2 MHz"1"436.2 MHz"1"1001"1"no"0"1"0"2"0"none"0
.SP SP2 0 220 -110 0 9 0 "lin"1"50MHz"1"1000MHz"1"1901"1"no"0"1"0"2"0"none"0
GND * 1 60 120 0 0 0
Pac P1 1 60 90 18 -26 0 "1"1"50 Ω"1"0 dBm"0"1 GHz"0"26.85"0"con_2"0
GND * 1 310 160 0 0 0
GND * 1 440 160 0 0 0
R R14 1 310 130 15 -18 1 "300 Ω"1"26.85"0"european"0"SMD0603"0
R R13 1 440 130 15 -18 1 "300 Ω"1"26.85"0"european"0"SMD0603"0
R R1 1 370 60 -18 15 0 "18 Ω"1"26.85"0"european"0"SMD0603"0
Sub SUB1 5 500 40 -26 54 0 "saw3.sch"0
SPfile X1 1 640 60 -26 -65 0 "GALI1_40mA_25C.s2p"1"2"0"polar"0"linear"0"open"0"none"0"amp"0"SOT23"0
GND * 1 710 130 0 0 0
GND * 1 640 120 0 0 0
Pac P2 1 710 110 18 -26 0 "2"1"50 Ω"1"0 dBm"0"1 GHz"0"26.85"0"con_2"0
Sub SUB3 1 160 40 -26 54 0 "lc_preselector.sch"0
</Components>
<Wires>
400 60 440 60
440 60 440 100
310 60 340 60
310 60 310 100
440 60 470 60
590 60 610 60
640 80 640 120
710 130 710 140
670 60 710 60
710 60 710 80
290 60 310 60
60 60 130 60
</Wires>
<Diagrams>
<Rect 60 451 360 220 31 #c0c0c0 1 00 1 0 2e+08 1e+09 1 -217.587 50 19.7804 1 -1 0.5 1 -1 -1 -1 "" "" "">
	<Legend 10 -100 0>
	<"G" "" #0000ff 2 3 0 0 0 1 "">
	  <Mkr 4.355e+08 400 -211 6 1 0 0 0 50>
	  <Mkr 4.355e+08 400 -151 6 1 0 0 0 50>
	  <Mkr 4.36e+08 400 -91 6 1 0 0 0 50>
	<"RL_in" "" #ff0000 2 3 0 0 0 1 "">
	<"RL_out" "" #00dc00 2 3 0 0 0 1 "">
</Rect>
</Diagrams>
<Paintings>
</Paintings>

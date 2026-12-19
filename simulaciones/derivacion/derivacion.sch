<QucsStudio Schematic 5.9>
<Properties>
View=-120.232,-337.306,1924.28,924.955,0.589541,158,113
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
Pac P1 1 460 310 18 -26 0 "1"1"50 Ω"1"0 dBm"0"1 GHz"0"26.85"0"con_2"0
GND * 1 460 340 0 0 0
Pac P2 1 840 310 18 -26 0 "2"1"50 Ω"1"0 dBm"0"1 GHz"0"26.85"0"con_2"0
GND * 1 840 340 0 0 0
GND * 1 650 460 0 0 0
R R2 1 700 430 17 -16 3 "1100 Ω"1"26.85"0"european"0"SMD0603"0
R R1 1 650 330 22 -38 1 "680 Ω"1"26.85"0"european"0"SMD0603"0
C C1 1 600 430 16 -21 3 "Cdet"1"0"0""0"neutral"0"SMD0603"0
.SP SP1 1 390 60 0 9 0 "lin"1"435MHz"1"438MHz"1"301"1"no"0"1"0"2"0"none"0
.AC AC1 0 390 -80 0 9 0 "lin"1"435MHz"1"438MHz"1"301"1"no"0"none"0
.SW SW1 0 560 -80 0 9 0 "AC1"1"Cdet"1"list"1"5"0"50"0"1.4p; 1.8p; 2p"1
Eqn Eqn1 1 750 50 0 8 0 "Perdida=dB(S[2,1])="1"yes"0
Eqn Eqn3 1 750 120 0 8 0 "RL_out=dB(S[2,2])="1"yes"0
Eqn Eqn4 1 750 -20 0 8 0 "RL_in=dB(S[1,1])="1"yes"0
Eqn Eqn2 0 750 -90 0 8 0 "Muestra=dB(AD8307.v/Main.v)="1"yes"0
.SW SW2 1 550 50 0 9 0 "SP1"1"Cdet"1"list"1"5"0"50"0"1.4p; 1.8p; 2p"1
</Components>
<Wires>
650 280 840 280
650 280 650 300
600 400 650 400
650 400 700 400
650 360 650 400 "AD8307" 710 360 20 ""
600 460 650 460
650 460 700 460
460 280 650 280 "Main" 540 230 56 ""
</Wires>
<Diagrams>
<Rect 1129 223 360 220 31 #c0c0c0 1 00 1 0 1 1 1 0 1 1 1 0 1 1 -1 -1 -1 "" "" "">
	<Legend 10 -100 0>
	<"dB(S[1,1])" "" #0000ff 2 3 0 0 0 0 "">
	  <Mkr 4.3572e+08/1.4e-12 151 -113 5 1 0 0 0 50>
	<"dB(S[2,1])" "" #ff0000 2 3 0 0 0 0 "">
	  <Mkr 4.3572e+08/1.4e-12 151 -293 5 1 0 0 0 50>
</Rect>
<Smith 1179 643 220 220 31 #c0c0c0 1 00 1 0 1 1 1 0 1 1 1 0 1 1 -1 -1 -1 "" "" "">
	<Legend 10 -100 0>
	<"S[1,1]" "" #0000ff 2 3 0 0 0 0 "">
	<"S[2,2]" "" #ff0000 2 3 0 0 0 0 "">
</Smith>
</Diagrams>
<Paintings>
</Paintings>

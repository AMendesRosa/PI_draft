<QucsStudio Schematic 5.9>
<Properties>
View=-665.12,-344.248,1991.76,1084.8,0.462664,338,117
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
Pac P1 1 100 260 18 -26 0 "1"1"50 Ω"1"0 dBm"0"1 GHz"0"26.85"0"con_2"0
GND * 1 100 290 0 0 0
L L1 1 330 230 -26 10 0 "86 uH"1"0"0""0"inductor_1mH"0
C C0 1 330 340 -26 17 0 "2 pF"1"0"0""0"neutral"0"SMD0603"0
R Rc 1 390 130 -18 15 0 "3.1 Ω"1"26.85"0"european"0"SMD0603"0
C C1 1 420 230 -26 17 0 "1.5514 fF"1"0"0""0"neutral"0"SMD0603"0
R R1 1 240 230 -18 15 0 "18 Ω"1"26.85"0"european"0"SMD0603"0
Eqn Eqn1 1 1310 120 0 8 0 "S21dB=dB(S[2,1])="1"yes"0
.SP SP1 1 0 110 0 9 0 "lin"1"100 MHz"1"800 MHz"1"7001"1"no"0"1"0"2"0"none"0
L Lc 1 250 130 -26 10 0 "68 nH"1"0"0""0"inductor_1mH"0
Pac P2 1 640 260 18 -26 0 "2"1"50 Ω"1"0 dBm"0"1 GHz"0"26.85"0"con_2"0
GND * 1 640 290 0 0 0
</Components>
<Wires>
270 230 300 230
360 230 390 230
450 230 500 230
180 340 300 340
180 230 210 230
180 230 180 340
360 340 500 340
500 230 500 340
100 230 180 230
280 130 360 130
180 130 220 130
180 130 180 230
420 130 500 130
500 130 500 230
500 230 640 230
</Wires>
<Diagrams>
<Rect 234 859 1051 446 31 #c0c0c0 1 00 1 4.3522e+08 50000 4.3622e+08 1 -35 5 3.01957 1 -1 0.5 1 -1 -1 -1 "" "" "">
	<Legend 10 -100 0>
	<"dB(S[1,1])" "" #0000ff 2 3 0 0 0 0 "">
	<"dB(S[2,1])" "" #ff0000 2 3 0 0 0 0 "">
	  <Mkr 4.357e+08 666 -419 6 1 1 0 0 50>
</Rect>
</Diagrams>
<Paintings>
</Paintings>

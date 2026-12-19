<QucsStudio Schematic 5.9>
<Properties>
View=-192.608,-127.62,1389,685.991,0.734694,237,22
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
SPfile X1 1 310 210 -26 -65 0 "GALI1_40mA_25C.s2p"1"2"0"polar"0"linear"0"short"0"none"0"amp"0"SOT23"0
Pac P1 1 190 250 18 -26 0 "1"1"50 Ω"1"0 dBm"0"1 GHz"0"26.85"0"con_2"0
Pac P2 1 430 250 18 -26 0 "2"1"50 Ω"1"0 dBm"0"1 GHz"0"26.85"0"con_2"0
GND * 1 310 330 0 0 0
.SP SP1 1 570 190 0 9 0 "lin"1"400MHz"1"470MHz"1"7001"1"no"0"1"0"2"0"none"0
</Components>
<Wires>
190 210 190 220
190 210 280 210
340 210 430 210
430 210 430 220
190 280 190 330
190 330 310 330
310 230 310 330
430 280 430 330
310 330 430 330
</Wires>
<Diagrams>
<Rect 798 197 360 220 31 #c0c0c0 1 00 1 4e+08 1e+07 4.7e+08 1 -40 20 20 1 -1 0.5 1 -1 -1 -1 "" "" "">
	<Legend 10 -100 0>
	<"dB(S[1,1])" "" #0000ff 2 3 0 0 0 0 "">
	  <Mkr 4.3572e+08 242 -107 5 1 0 0 0 50>
	<"dB(S[2,1])" "" #ff0000 2 3 0 0 0 0 "">
	  <Mkr 4.3572e+08 242 -247 5 1 0 0 0 50>
	<"dB(S[2,2])" "" #00dc00 2 3 0 0 0 1 "">
	  <Mkr 4.3572e+08 242 -167 5 1 0 0 0 50>
</Rect>
<Smith 798 497 220 220 31 #c0c0c0 1 00 1 0 1 1 1 0 1 1 1 0 1 1 -1 -1 -1 "" "" "">
	<Legend 10 -100 0>
	<"S[1,1]" "" #0000ff 2 3 0 0 0 0 "">
	<"S[2,2]" "" #ff0000 2 3 0 0 0 0 "">
</Smith>
</Diagrams>
<Paintings>
</Paintings>
